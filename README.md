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

## 文献索引示例

[下载 Excel 示例（.xlsx）](https://raw.githubusercontent.com/oli66666/ReadingMind/main/examples/%E6%96%87%E7%8C%AE%E7%B4%A2%E5%BC%95-2026%201218.xlsx) · [查看大图](examples/preview.png)

![ReadingMind Excel 文献索引，展示文件夹、阅读状态、阅读程度、论文信息、文章类型和阅读笔记](examples/preview.png)

示例收录 7 篇文献。A 列「所在文件夹」按研究主题归档，I 列「文章类型」按文章的研究设计和主要贡献分类。同在「公共卫生」文件夹的三篇实证研究就采用了三种不同的方法。

| I 列文章类型 | 示例中的判断依据 |
| --- | --- |
| 定性 | 通过半结构式访谈和框架分析，了解护理机构员工对疫苗的看法 |
| 定量 | 用队列数据比较两种疫苗的效果 |
| 混合方法 | 先分析疫苗登记数据，再用访谈解释定量结果 |
| 方法论 | 提出 Transformer 网络架构并评估其表现 |
| 理论/概念 | 阐述计划行为理论及其核心概念 |
| 综述 | 梳理 Transformer 模型的研究进展 |
| 其他 | 示例为社论。证据不足时，ReadingMind 会留空并提示核实 |

文献来源可通过 H 列的 DOI 链接查看。预印本年份按 arXiv 首次提交时间填写。文件名、阅读记录和备注均为演示数据。最后一行展示新入库状态。下载后可在 B、C、J 列试用下拉菜单。

## 使用说明

> 请用 ReadingMind 把这批论文归档到 Research 文件夹，更新 Excel 文献索引并同步到 Zotero。如果需要新建主题，请先问我。

- **批量整理**　为确保整理准确，每批最多处理 10 篇文献。一次提交超过 10 篇时，ReadingMind 会自动分批处理，逐批核验。
- **全文获取**　优先使用已有 PDF 和公开全文。需要机构权限时先询问，由用户在可信页面登录。预览和摘要不会标记为已下载。
- **Excel 文献索引**　ReadingMind 会根据论文全文自动判断文章类型，并在文献下载后自动更新 Excel 文献索引。你可以通过下拉菜单选择阅读状态、阅读程度和阅读笔记类型。
- **自动连接 Zotero**　在已授权且能连接 Zotero 的环境中，下载文献后，ReadingMind 会自动将 PDF 添加到对应条目（Item）下，并将条目归入相应分类。已有条目会直接复用，尚无条目时会自动创建。

## 使用条件

本技能依赖运行平台提供的文件、联网、表格和 Zotero 访问能力。仅能上传和下载文件时，可取回更新后的索引副本，原电脑上的文件不会自动改变。首次试用建议使用测试目录。

[技能规则](reading-mind/SKILL.md) · [只读核验脚本](reading-mind/scripts/library_check.py)（Python 3.9+，仅用标准库）
