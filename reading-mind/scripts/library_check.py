"""Read-only filing checks for numbered PDFs and standard A:K XLSX indexes."""
import argparse
from datetime import datetime
import hashlib
import json
import posixpath
import re
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile, BadZipFile


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        if b"%PDF-" not in stream.read(1024):
            raise ValueError(f"Missing PDF header: {path}")
        stream.seek(0)
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def plan(folder, title, pdf):
    numbered, same = [], []
    source = digest(pdf) if pdf else None
    for p in folder.iterdir():
        if p.is_symlink() or not p.is_file() or p.suffix.lower() != ".pdf":
            continue
        if source and p.stat().st_size == pdf.stat().st_size:
            try:
                if digest(p) == source:
                    same.append(p.name)
            except ValueError:
                pass
        if re.search(r'(?i)[ _.-](?:SI|CN|supplement(?:ary)?|appendix|中文译稿)$', p.stem):
            continue
        m = re.match(r'^([0-9]+)([ ._、)-]+)\S', p.stem)
        if m:
            numbered.append((int(m[1]), m[1], m[2], p.name))
    numbered.sort(reverse=True)
    last, digits, sep, _ = numbered[0] if numbered else (0, '00', ' ', '')
    clean = re.sub(r'[\\/:*?"<>|\x00-\x1f]', '-', title).strip(' .')
    if not clean:
        raise ValueError("Empty title")
    name = str(last + 1).zfill(len(digits)) + sep + clean + '.pdf'
    if len(name.encode()) > 255:
        raise ValueError("Filename requires shortening")
    review = (len({x[2] for x in numbered}) > 1 or 1900 <= last <= 2100
              or len({x[0] for x in numbered}) != len(numbered))
    return dict(proposed=None if same or review else name, identical=same,
                samples=[x[3] for x in numbered[:4]], review=review)


LISTS = {
    'B': '已读,未读',
    'C': '精读,略读',
    'J': '中文精读阅读笔记,中文略读阅读笔记,英文精读阅读笔记,英文略读阅读笔记',
}


def check_layout(z, root, records, issues):
    headers = [i for i, r in records if r.get('J') == '阅读笔记']
    if len(headers) != 1:
        issues.append('Expected one 阅读笔记 header in J')
        return
    header = headers[0]
    lines = {i for i, r in records if int(i) > int(header) and r.get('D', '').strip()}
    if not lines:
        lines.add(str(int(header) + 1))
    xfs = ET.fromstring(z.read('xl/styles.xml')).find('{*}cellXfs')
    centered = {str(i) for i, xf in enumerate(xfs)
                if xf.find('{*}alignment[@horizontal="center"]') is not None}
    default = next((c.get('style', '0') for c in root.findall('.//{*}col')
                    if int(c.get('min')) <= 6 <= int(c.get('max'))), '0')
    styles = {c.get('r'): c.get('s', default) for c in root.findall('.//{*}c')}
    ranges = []
    for dv in root.findall('.//{*}dataValidation'):
        for area in dv.get('sqref', '').replace('$', '').split():
            m = re.fullmatch(r'([A-Z])(\d+)(?::([A-Z])(\d+))?', area)
            if m:
                ranges.append((m[1], int(m[2]), m[3] or m[1], int(m[4] or m[2]), dv))
    for i in sorted(lines | {header}, key=int):
        if styles.get('F' + i, default) not in centered:
            issues.append(f'F{i} not horizontally centered')
        for col, opts in LISTS.items():
            rules = [d for a, lo, b, hi, d in ranges if a <= col <= b and lo <= int(i) <= hi]
            if i == header:
                if rules:
                    issues.append(f'{col}{i} header has validation')
                continue
            if len(rules) != 1:
                issues.append(f'{col}{i} missing or overlapping validation')
                continue
            d = rules[0]
            if (d.get('type') != 'list' or d.get('showDropDown') in ('1','true')
                    or d.findtext('{*}formula1', '').strip().lstrip('=') != f'"{opts}"'):
                issues.append(f'{col}{i} incorrect dropdown')


def rows(book, sheet, issues):
    with ZipFile(book) as z:
        def xml(name):
            return ET.fromstring(z.read(name))
        tab = next((s for s in xml('xl/workbook.xml').iterfind('.//{*}sheet')
                    if s.get('name') == sheet), None)
        if tab is None:
            raise ValueError("Worksheet not found")
        rid = next(v for k, v in tab.attrib.items() if k.endswith('}id'))
        target = next(r.get('Target') for r in xml('xl/_rels/workbook.xml.rels')
                      if r.get('Id') == rid)
        path = posixpath.normpath(posixpath.join('xl', target)).lstrip('/')
        def txt(node):
            return ''.join(t.text or '' for t in node.iterfind('.//{*}t'))
        strings = [txt(s) for s in xml('xl/sharedStrings.xml')] if 'xl/sharedStrings.xml' in z.namelist() else []
        root = xml(path)
        records = []
        for row in root.iterfind('.//{*}row'):
            data = {}
            for c in row.findall('{*}c'):
                col = c.get('r').rstrip('0123456789')
                value = c.findtext('{*}v') or ''
                if c.get('t') == 's':
                    value = strings[int(value)]
                elif c.get('t') == 'inlineStr':
                    value = txt(c)
                if c.find('{*}f') is not None and col in ('B','C','J','K'):
                    value = '[formula]'
                data[col] = value
            records.append((row.get('r'), data))
        check_layout(z, root, records, issues)
        return records


def verify(book, sheet, pdf, attachment):
    sha = digest(pdf)
    def norm(s):
        return unicodedata.normalize('NFC', s)
    issues = []
    try:
        if not re.fullmatch(r'文献索引-[0-9]{4} [0-9]{4}\.xlsx', book.name):
            raise ValueError()
        datetime.strptime(book.name, '文献索引-%Y %m%d.xlsx')
    except ValueError:
        issues.append('Expected 文献索引-YYYY MMDD.xlsx with a valid date')
    hits = [(i, r) for i, r in rows(book, sheet, issues)
            if norm(r.get('D', '')) == norm(pdf.name)
            and norm(r.get('A', '').replace('\\', '/').rstrip('/').split('/')[-1]) == norm(pdf.parent.resolve().name)]
    if len(hits) != 1:
        issues.append(f"Expected one folder + filename match, found {len(hits)}")
    else:
        row = hits[0][1]
        issues += [f"{k} not blank" for k in 'BCJK' if row.get(k)]
        issues += [f"{k} missing" for k in 'ADEFGHI' if not row.get(k, '').strip()]
    if attachment and sha != digest(attachment):
        issues.append("Attachment differs")
    return dict(rows=[i for i, _ in hits], sha256=sha, issues=issues)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest='mode', required=True)
    p = modes.add_parser('plan')
    p.add_argument('folder', type=Path)
    p.add_argument('title')
    p.add_argument('--pdf', type=Path)
    v = modes.add_parser('verify')
    v.add_argument('book', type=Path)
    v.add_argument('sheet')
    v.add_argument('pdf', type=Path)
    v.add_argument('--attachment', type=Path)
    args = parser.parse_args()
    try:
        result = (plan(args.folder, args.title, args.pdf) if args.mode == 'plan'
                  else verify(args.book, args.sheet, args.pdf, args.attachment))
    except (OSError, ValueError, BadZipFile, ET.ParseError, KeyError, IndexError, StopIteration) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(bool(result.get('issues'))))
