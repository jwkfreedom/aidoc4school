# -*- coding: utf-8 -*-
"""按模板 <head>（CSS）组装单文件知识点页面。

用法：
  python build_page.py --template <模板.html> --body <正文片段目录或文件> --out <输出.html>
      --title "页面 title" --desc "meta description" --source "原文件.txt"
      --brand "物" --brand-title "物理知识点梳理" --brand-sub "沪教版 · 必修第二册"
      [--icon "φ"] [--footer-note "离线单文件 HTML · 目录与样式已内嵌 · 支持 A4 打印"]

正文片段目录内的 *.html 按文件名排序拼接；片段里应有且只有一个 <h1 id="...">。
目录（侧栏 + 移动端）由正文里的 <h2 id> / <h3 id> 自动生成，锚点与标题一一对应。
"""
import argparse
import io
import os
import re
import sys
from urllib.parse import quote

HEAD_CUT = '</head>'

PAGE = '''<body id="top">
  <a class="skip-link" href="#main-content">跳到正文</a>
  <div class="layout">
    <aside class="sidebar">
      <a class="brand" href="#top" aria-label="返回页面顶部">
        <span class="brand-mark" aria-hidden="true">{BRAND}</span>
        <span class="brand-copy"><strong>{BRAND_TITLE}</strong><small>{BRAND_SUB}</small></span>
      </a>
      <div class="toc-label">目录</div>
      <nav class="toc" aria-label="章节目录"><ul>
{TOC}
</ul></nav>
    </aside>
    <main id="main-content">
      <details class="mobile-toc"><summary>展开章节目录</summary><nav class="toc" aria-label="移动端章节目录"><ul>
{TOC}
</ul></nav></details>
      <div class="sheet">
        <article>
{CONTENT}
        </article>
        <footer class="doc-footer">
          <span>原文件：{SOURCE}</span>
          <span>{FOOTER_NOTE}</span>
        </footer>
      </div>
    </main>
  </div>
  <a class="to-top" href="#top" aria-label="返回顶部" title="返回顶部">↑</a>
</body>
</html>
'''


def read(path):
    with io.open(path, encoding='utf-8') as f:
        return f.read()


def collect_body(body_arg):
    if os.path.isdir(body_arg):
        names = sorted(n for n in os.listdir(body_arg) if n.lower().endswith('.html'))
        if not names:
            sys.exit('ERROR: no *.html shard in %s' % body_arg)
        parts = [read(os.path.join(body_arg, n)) for n in names]
    else:
        parts = [read(body_arg)]
    return '\n'.join(p.rstrip() for p in parts)


def strip_tags(s):
    s = re.sub(r'<[^>]+>', '', s)
    s = (s.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<')
          .replace('&gt;', '>').replace('&quot;', '"').replace('&#39;', "'"))
    return re.sub(r'\s+', ' ', s).strip()


def build_toc(content):
    heads = re.findall(r'<(h2|h3)\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</\1>', content, flags=re.S | re.I)
    lines = []
    open_h2 = False
    open_ul = False
    for tag, hid, text in heads:
        label = strip_tags(text)
        if tag.lower() == 'h2':
            if open_ul:
                lines.append('</ul>')
                open_ul = False
            if open_h2:
                lines.append('</li>')
            lines.append('<li><a href="#%s">%s</a>' % (hid, label))
            open_h2 = True
        elif not open_h2:
            # 首个标题就是 h3 时的兜底：作为顶层条目
            lines.append('<li><a href="#%s">%s</a></li>' % (hid, label))
        else:
            if not open_ul:
                lines[-1] = lines[-1] + '\n<ul>'
                open_ul = True
            lines.append('<li><a href="#%s">%s</a></li>' % (hid, label))
    if open_ul:
        lines.append('</ul>')
    if open_h2:
        lines.append('</li>')
    return '\n'.join(lines)


def favicon(glyph):
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>"
        "<rect width='64' height='64' rx='14' fill='#0c6d75'/>"
        "<text x='32' y='44' font-family='Segoe UI Symbol,Noto Sans SC,sans-serif' "
        "font-size='34' fill='#ffffff' text-anchor='middle'>" + glyph + "</text></svg>"
    )
    return "data:image/svg+xml," + quote(svg, safe='')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--template', required=True)
    ap.add_argument('--body', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--title', required=True)
    ap.add_argument('--desc', default='')
    ap.add_argument('--source', default='')
    ap.add_argument('--brand', required=True)
    ap.add_argument('--brand-title', required=True)
    ap.add_argument('--brand-sub', required=True)
    ap.add_argument('--icon', default='')
    ap.add_argument('--footer-note', default='离线单文件 HTML · 目录与样式已内嵌 · 支持 A4 打印')
    a = ap.parse_args()

    tpl = read(a.template)
    cut = tpl.find(HEAD_CUT)
    if cut < 0:
        sys.exit('ERROR: template has no </head>')
    head = tpl[:cut]

    if not re.search(r'<title>.*?</title>', head, flags=re.S):
        sys.exit('ERROR: template head has no <title>')
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % a.title, head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="%s">' % a.desc, head, count=1)
    head = re.sub(r'<meta name="source-markdown" content="[^"]*">',
                  '<meta name="source-markdown" content="%s">' % a.source, head, count=1)
    if a.icon:
        head = head.rstrip() + '\n  <link rel="icon" href="%s">\n' % favicon(a.icon)

    content = collect_body(a.body)
    if len(re.findall(r'<h1\b', content, flags=re.I)) != 1:
        sys.exit('ERROR: body must contain exactly one <h1>')
    toc = build_toc(content)

    page = PAGE.replace('{TOC}', toc).replace('{CONTENT}', content)
    page = (page.replace('{BRAND}', a.brand)
                .replace('{BRAND_TITLE}', a.brand_title)
                .replace('{BRAND_SUB}', a.brand_sub)
                .replace('{SOURCE}', a.source)
                .replace('{FOOTER_NOTE}', a.footer_note))

    out_dir = os.path.dirname(os.path.abspath(a.out))
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    with io.open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(head + '</head>\n' + page)
    print('wrote %s' % a.out)
    print('h2=%d h3=%d chars=%d' % (len(re.findall(r'<h2\b', content, flags=re.I)),
                                    len(re.findall(r'<h3\b', content, flags=re.I)),
                                    len(content)))


if __name__ == '__main__':
    main()
