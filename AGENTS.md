# AGENTS.md — aidoc4school 仓库约定

面向在本仓库工作的 Agent。动手前先读完本文件；页面生产的完整流程见 `skills/aidoc4school-page-builder/SKILL.md`。

## 目录

```
index.html                          唯一入口页（卡片列表 + 学科筛选）
chemistry-g10-s1-framework.html     化学知识框架 · 沪科技版必修第一册（同时是页面模板，CSS 在其 <head>）
chemistry-g10-s1-framework.md       同上，Markdown 源文
chemistry-g10-s1-ch3-1-sulfur.html  化学 3.1 硫及其重要化合物
geography-g10-s1-framework.html     地理知识框架 · 中图中华地图版必修第一册
math-g10-s2-notes.html              数学知识点梳理 · 沪教版必修第二册
physics-g10-s2-notes.html           物理知识点梳理 · 沪教版必修第二册
skills/                             技能源码（版本化管理，见下方"接回技能目录"）
scripts/link-skill.ps1              在新机器上建立 .user_skills 联接
temp/  _shots/  task/               中间件与截图，**不入库**（见 .gitignore）
```

## 文件名规范

- 全部英文小写 slug：`<subject>-g10-s<1|2>-<type>.<html|md>`；`subject` 用 `chemistry / geography / math / physics`，`type` 用 `framework`、`notes`、`ch3-1-sulfur` 这类语义词。
- 中文标题只写在页面内（`<h1>`、`<title>`）和 `index.html` 的 `title` 字段，不进文件名。
- 新页面放仓库根目录；正文分片、PDF、截图放 `temp/`、`_shots/`。

## index.html 规则

- `FILES` 每条：`path` 只写**文件名**（相对本页），卡片链接由 `encodeURI` 生成，禁止绝对路径或 `file://`。
- 新条目排最前；`size` 取实际 KB，`updated` 取 `MM-DD HH:mm`。
- 学科计数由 `counts()` 按 `data-subject` 统计，新增学科只需补 `.chip` 按钮；但页头 `<h1>` 与 `.hero-meta` 的学科·教材列表要手工同步。
- `temp/`、`_shots/`、`task/` 里的东西不登记。

## 页面生产

用 `skills/aidoc4school-page-builder/` 的脚本，不要手写 CSS、不要复制模板 body：

1. `scripts/build_page.py` — 复用模板 `<head>`，拼接 `temp/<slug>/*.html` 分片，自动生成侧栏与移动端目录，内联 SVG favicon。
2. `scripts/check_html.py` — 标签闭合、id 唯一、锚点存在、表格 `colgroup` 列宽和 100% + `table-layout:fixed`、无外链；要求 `problems=0`。
3. `scripts/update_index.py` — 按 `path` 增改 `FILES`、补学科按钮、计数改数据驱动（幂等）。
4. `scripts/verify_index.py` — 要求 `RESULT OK`（相对路径、文件存在、卡片数 = FILES 条数、计数一致）。

已知遗留：`chemistry-g10-s1-framework.html`、`geography-g10-s1-framework.html` 的部分表格没有 `colgroup`（历史文件），改动它们时再补齐，不要为通过校验去批量改版式。

## 环境

- Windows + PowerShell：不要用 `&&`、heredoc、管道传中文；路径含中文/括号时用 `-LiteralPath`；复杂逻辑写成 `.py` 再调用，避免多层引号。
- 中文正文用全角标点；理科符号用 Unicode（m/s²、α、ω、√），不用 LaTeX。

## 接回技能目录（换电脑时）

技能只有在 `<workspace>/.user_skills/<name>/SKILL.md` 才会被加载，而仓库在 `D:\` 下，两者不是同一位置。做法是用目录联接把仓库指过去：

```powershell
git clone <repo> ; cd <repo>
powershell -ExecutionPolicy Bypass -File scripts\link-skill.ps1
```

之后 `git pull` 就等于更新技能；在本机改技能也是直接改 `skills/` 下的文件并提交。
