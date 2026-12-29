# 模板速查（aidoc4school 知识点页面）

## 模板与复用方式

- 模板文件：`D:\github\aidoc4school\chemistry-g10-s1-framework.html`
- 只复用它的 `<head>`（内含全部 CSS 变量与组件样式，约 1—560 行），`</head>` 之后的 body 由 `scripts/build_page.py` 生成，不要手抄 CSS。
- 打印规则已内置：`@page { size: A4; margin: 15mm 13mm }`，打印时隐藏 `.sidebar`、`.to-top`。不要改动。

## 可直接使用的组件（类名必须与模板一致）

| 用途 | 写法 |
|---|---|
| 页首信息卡 | `<blockquote class="meta"><p><strong>适用教材</strong>：…<br /><strong>覆盖范围</strong>：…</p></blockquote>` |
| 一句话主线 / 导语 | `<blockquote class="lead"><p>…</p></blockquote>` |
| 易错 / 警示框 | `<blockquote class="warning"><p><strong>【易错】</strong>…</p></blockquote>` |
| 例题解答框 | `<blockquote class="aside"><p><strong>解</strong>：…<br /><strong>答案</strong>：…</p></blockquote>` |
| 表格 | `<div class="table-wrap"><table style="table-layout:fixed"><colgroup><col style="width:22%">…</colgroup><thead>…</thead><tbody>…</tbody></table></div>` |
| 公式块 | `<pre><code>sin(α ± β) = sinα·cosβ ± cosα·sinβ</code></pre>` |
| 复盘清单 | `<ul><li class="task-item">…</li></ul>` |
| 行内符号 | `<code>α</code>、<code>sin²α + cos²α = 1</code>`；<strong>【必背】/【拓展】/【易错】</strong> |

硬约束：
- 每张表必须有 `<colgroup>` 且列宽和 = 100%，`<table>` 上带 `style="table-layout:fixed"`，否则 `check_html.py` 报错。
- 表格单元格里不要塞 `<pre>`；公式放 `pre>code` 或 `<code>`。
- 不引入外部字体、CDN、图片文件；全部内联（图标用 data-URI SVG，见 `build_page.py --icon`）。

## id 与标题约定

- 正文 `<h1 id="<前缀>-top">`，`<h2 id="<前缀>-<块名>">`，`<h3 id="<前缀>-<块名>-<序号>">`；目录由脚本按 h2/h3 自动生成，锚点必须存在。
- 前缀示例：化学 `c-`、地理 `g-`、数学 `m-`、物理 `p-`。

## 页面骨架（内容顺序，化学/地理框架已验证）

1. `h1` + `blockquote.meta`（适用教材 / 覆盖范围 / 使用说明）+ 符号约定段 + `blockquote.lead`（一句话主线）
2. 一、学习地图：章节关系图（`pre>code`）＋「章—核心考点—必须会做的事—常见题型」表＋复习顺序建议＋时间分配
3. 二…五、分章正文：每节 = 定义/条件（分点）→ 公式与判定（表格或 pre）→ 例题（题干 + `blockquote.aside` 解）→ `blockquote.warning` 易错
4. 六、公式速查（若干张表）
5. 七、模型 / 解题模板（编号步骤）
6. 八、易错点清单（`blockquote.warning` 内逐条编号）
7. 九、复盘清单（`li.task-item`，每条可独立自查）
8. 十、整理说明（来源、教材依据、标记说明、数据口径、页面样式）

## 内容质量口径（用户要求「照这个就能复习」）

- 只抄纲要不够：每个知识点要补「为什么 / 什么时候用 / 怎么算 / 常见错法」。
- 每个公式给适用条件和一处推导或来源，不只给结论。
- 例题必须带完整解题过程与答案，多解要讨论（如 SSA、开方符号、周期）。
- 易错点写成「错法 → 正确做法」，复盘清单写成可打勾的自测句。
- 单位、符号、上下标用 Unicode（m/s²、α、π、√），不要用 LaTeX。
