---
name: aidoc4school-page-builder
description: 在 aidoc4school 学习资料仓库（D:\github\aidoc4school）按《chemistry-g10-s1-framework.html》模板生产单文件知识点 HTML，并把新页面登记进 index.html。用于：把 txt / 图片 / 课本笔记整理成可打印的知识点梳理页；按既有模板新建或重排学科框架页；给已有页面补章节、例题、易错点；新增页面后更新 index.html 的卡片列表与学科筛选（链接一律相对路径）。触发词：按模板生成 html、按化学框架的格式、整理成知识点梳理、更新 index.html、加到入口页。
---

# aidoc4school 知识点页面生产

## 产出规格（先记住，再动手）

- 新页面放在仓库根目录 `D:\github\aidoc4school\`，**单文件自包含**（CSS 内联、图标 data-URI、无外链），文件名采用「上海高一<学科><学期>知识点梳理（<教材>必修第X册）.html」。
- 版式全部来自模板 `<head>`；正文由 `scripts/build_page.py` 组装，不手写 CSS、不复制模板 body。
- 生成后必须登记 `index.html`：`FILES` 里 `path` 只写**文件名**，卡片用 `encodeURI` 生成相对链接，禁止绝对路径或 `file://`。
- 中间件（正文分片、PDF、截图）放 `temp/`、`_shots/`，**不入** `index.html`。

## 步骤

### 1. 读模板速查

首次执行或模板可能改版时，先读 `references/template-cheatsheet.md`：组件类名、表格硬约束、id 约定、页面骨架、内容质量口径都在里面。

### 2. 拆解原始材料，写正文分片

在 `temp\<slug>\` 下按小节写 `01_head.html`、`02_*.html`…（文件名排序即拼接顺序，UTF-8、LF）。分片内容要求：

- `01_head.html`：`<h1 id="<前缀>-top">` + `blockquote.meta` + 符号约定 + `blockquote.lead`（一句话主线）。
- 每章一个或多个分片；每节写「定义/条件 → 公式与判定（表格或 pre） → 例题 + `blockquote.aside` 解 → `blockquote.warning` 易错」。
- 例题连续编号（例1、例2…），答案写进 `aside` 的「解」，多解必须讨论。
- 收尾：公式速查表、解题模板、易错点清单、`li.task-item` 复盘清单、整理说明（来源 / 教材依据 / 标记说明 / 数据口径）。
- 原始纲要只是索引，必须扩写到「照这页就能复习」：补推导、适用条件、判别方法、典型错法。

### 3. 组装页面

```powershell
python "<skill>\scripts\build_page.py" `
  --template "D:\github\aidoc4school\chemistry-g10-s1-framework.html" `
  --body "D:\github\aidoc4school\temp\<slug>" `
  --out "D:\github\aidoc4school\<上海高一X下学期知识点梳理（…）.html>" `
  --title "上海高一X下学期知识点梳理｜沪教版必修第二册" `
  --desc "一句话描述" --source "上海高一X下学期知识点整理.txt" `
  --brand "物" --brand-title "物理知识点梳理" --brand-sub "沪教版 · 必修第二册" `
  --icon "φ"
```

`--brand` 是侧栏单字标记（化/地/数/物），`--icon` 是浏览器标签图标里的符号（∑、φ、△）。脚本会校验正文只有一个 `<h1>`，并自动从 h2/h3 生成侧栏与移动端两份目录。

### 4. 自检（必须通过）

```powershell
python "<skill>\scripts\check_html.py" "D:\github\aidoc4school\<新页面>.html"
```

要求 `problems=0`（标签闭合、id 唯一、锚点存在、每表 colgroup 列宽和 100%、无外链）。
版式复核优先看打印效果：Edge `--headless --print-to-pdf` 出 A4 PDF，抽查首尾与含表格的页；需要像素级自检时按 `html` Skill 的 `shot.py` 跑桌面+移动两端。

### 5. 登记 index.html

```powershell
python "<skill>\scripts\update_index.py" --index "D:\github\aidoc4school\index.html" `
  --page "<新文件名>.html" --title "<卡片标题>" --subject 物理 `
  --sub "沪教版必修第二册 · 全册" --desc "一句话卡片描述" `
  --pills "曲线运动,万有引力,机械能,近代物理" --scale "4 章"
```

脚本行为：`FILES` 里按 `path` 增改（新条目排最前，重复执行幂等）；`size` 取文件实际 KB、`updated` 取修改时间 `MM-DD HH:mm`；自动为新学科补 `.chip` 筛选按钮，并把 `counts()` 改成数据驱动（按 `data-subject` 计数），因此**新增学科不需要手改计数逻辑**。
```powershell
python "<skill>\scripts\verify_index.py" "D:\github\aidoc4school\index.html"
```

要求 `RESULT OK`：FILES 全是相对路径、对应文件都在、渲染卡片数 = FILES 条数、学科计数与页脚「共 N 份资料」一致。新增学科后记得同步页头 `<h1>` 与 `.hero-meta` 的学科·教材列表（这部分脚本不改，手工维护）。

### 6. 交付

用 `present_files` 交付新页面（必要时连同 `index.html`），`name` 直接用文件名。回复不超过 8 行：说明产出的章节数、表格数、例题数、易错与复盘条数，以及已登记入口页。

## 硬规则

- 不覆盖、不改名、不删除仓库里非本流程产生的文件；已有页面要改就改分片后重建（直接改成品会在下次重建时被覆盖）。
- 页面里的一切数值口径（g 取值、近似值、教材版本）写进「整理说明」，答题口径要与正文一致。
- 中文正文用全角标点；数学、物理符号用 Unicode（m/s²、α、ω、√），不要 LaTeX。
- 命令在 Windows PowerShell 下执行：不要用 `&&`、heredoc、管道传中文；复杂逻辑写成 .py 再调用。
