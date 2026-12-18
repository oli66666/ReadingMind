# ReadingMind

**A literature management skill for Codex and Claude.** File research PDFs by topic, maintain an Excel index, and sync articles and attachments with Zotero.

把 DOI、论文链接、引用清单或已有 PDF 交给 ReadingMind。它会先查重，再按研究主题归档、续编文件编号，并核对 Excel 索引和 Zotero 附件。

## 下载与安装

| 平台 | 安装包 | 用法 |
| --- | --- | --- |
| Codex | [下载 Codex ZIP](https://raw.githubusercontent.com/oli66666/ReadingMind/main/ReadingMind-Codex.zip) | 解压到 `~/.agents/skills/`，新会话输入 `$reading-mind` |
| Claude | [下载 Claude ZIP](https://raw.githubusercontent.com/oli66666/ReadingMind/main/ReadingMind-Claude.zip) | 在 Customize → Skills 上传 ZIP 并启用 |
| Claude Code | [下载 Claude ZIP](https://raw.githubusercontent.com/oli66666/ReadingMind/main/ReadingMind-Claude.zip) | 解压到 `~/.claude/skills/`，输入 `/reading-mind` |

详见[安装说明](安装说明.md)。请下载对应平台的安装包，GitHub 的整仓 ZIP 包含两个版本和源文件。

## 第一次使用

> 请用 ReadingMind 把这批论文归档到 Research 文件夹，更新 Excel 文献索引并同步到 Zotero。如果需要新建主题，请先问我。

- **批量整理**　每批最多 10 篇。提交 23 篇时会分成 10、10、3 篇处理，逐批核验，重复条目只补缺项。
- **全文获取**　优先使用已有 PDF 和公开全文。需要机构权限时先询问，由用户在可信页面登录。预览和摘要不会标记为已下载。
- **Excel 索引**　按论文正文判断文章类型。阅读状态、阅读程度和阅读笔记由用户下拉选择。每个文献库维护一份按更新日期命名的索引。
- **Zotero**　复用已有条目，核对目标分类和 PDF 子附件。无法连接时可导出 RIS，待用户导入并关联附件。

## 使用条件

本技能依赖运行平台提供的文件、联网、表格和 Zotero 访问能力。仅能上传和下载文件时，可取回更新后的索引副本，原电脑上的文件不会自动改变。首次试用建议使用测试目录。

[技能规则](reading-mind/SKILL.md) · [只读核验脚本](reading-mind/scripts/library_check.py)（Python 3.9+，仅用标准库）
