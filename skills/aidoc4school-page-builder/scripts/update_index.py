# -*- coding: utf-8 -*-
"""把一份新页面登记进 index.html：写 FILES 数组、补学科筛选按钮、把计数逻辑改为数据驱动。

用法：
  python update_index.py --index index.html --page "上海高一物理下学期知识点梳理（沪教版必修第二册）.html"
      --title "上海高一物理下学期知识点梳理" --subject 物理
      --sub "沪教版必修第二册 · 全册"
      --desc "四章框架：曲线运动、万有引力、机械能、近代物理。"
      --pills "曲线运动,万有引力,机械能,近代物理,易错点"
      --scale "4 章"
  [--size "108 KB"] [--updated "12-29 10:20"] [--dry-run]

--size / --updated 省略时按页面文件的实际大小与修改时间生成。
path 只写文件名（相对 index.html），不写绝对路径。
"""
import argparse
import datetime
import io
import os
import re
import sys


def read(path):
    with io.open(path, encoding='utf-8') as f:
        return f.read()


def write(path, s):
    with io.open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(s)


def js_str(v):
    return str(v).replace('\\', '\\\\').replace('"', '\\"')


def parse_entries(block):
    entries = []
    for obj in re.findall(r'\{[^{}]*\}', block):
        e = {}
        for key in ('path', 'title', 'subject', 'sub', 'desc', 'scale', 'size', 'updated'):
            m = re.search(r'%s\s*:\s*"((?:[^"\\]|\\.)*)"' % key, obj)
            e[key] = m.group(1).replace('\\"', '"') if m else ''
        m = re.search(r'pills\s*:\s*\[(.*?)\]', obj, flags=re.S)
        e['pills'] = re.findall(r'"([^"]*)"', m.group(1)) if m else []
        if e['path']:
            entries.append(e)
    return entries


def dump_entries(entries):
    out = []
    for e in entries:
        out.append('    {')
        out.append('      path: "%s",' % js_str(e['path']))
        out.append('      title: "%s",' % js_str(e['title']))
        out.append('      subject: "%s",' % js_str(e['subject']))
        out.append('      sub: "%s",' % js_str(e['sub']))
        out.append('      desc: "%s",' % js_str(e['desc']))
        pills = ', '.join('"%s"' % js_str(p) for p in e['pills'])
        out.append('      pills: [%s],' % pills)
        out.append('      scale: "%s",' % js_str(e['scale']))
        out.append('      size: "%s",' % js_str(e['size']))
        out.append('      updated: "%s"' % js_str(e['updated']))
        out.append('    }' + (',' if e is not entries[-1] else ''))
    return '\n'.join(out)


COUNTS_JS = '''  function counts() {
    var bySubject = {};
    FILES.forEach(function (f) {
      bySubject[f.subject] = (bySubject[f.subject] || 0) + 1;
    });
    document.getElementById("totalCount").textContent = FILES.length;
    Array.prototype.forEach.call(document.querySelectorAll(".chip"), function (b) {
      var s = b.getAttribute("data-subject");
      var em = b.querySelector("em");
      if (em) em.textContent = s === "all" ? FILES.length : (bySubject[s] || 0);
    });
    document.getElementById("footStamp").textContent =
      "共 " + FILES.length + " 份资料 · 最近更新 " + (FILES[0] ? FILES[0].updated : "—");
  }'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--index', required=True)
    ap.add_argument('--page', required=True)
    ap.add_argument('--title', required=True)
    ap.add_argument('--subject', required=True)
    ap.add_argument('--sub', default='')
    ap.add_argument('--desc', default='')
    ap.add_argument('--pills', default='')
    ap.add_argument('--scale', default='')
    ap.add_argument('--size', default='')
    ap.add_argument('--updated', default='')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    index_dir = os.path.dirname(os.path.abspath(a.index))
    page_abs = os.path.join(index_dir, a.page) if not os.path.isabs(a.page) else a.page
    if not os.path.isfile(page_abs):
        sys.exit('ERROR: page not found: %s' % page_abs)
    if os.path.isabs(a.page) or a.page.startswith('file:'):
        sys.exit('ERROR: --page 只能是相对 index.html 的文件名')

    if not a.size:
        a.size = '%d KB' % max(1, int(round(os.path.getsize(page_abs) / 1024.0)))
    if not a.updated:
        a.updated = datetime.datetime.fromtimestamp(os.path.getmtime(page_abs)).strftime('%m-%d %H:%M')

    html = read(a.index)

    m = re.search(r'(  var FILES = \[)(.*?)(\n  \];)', html, flags=re.S)
    if not m:
        sys.exit('ERROR: cannot locate "var FILES = [" block in index.html')
    entries = parse_entries(m.group(2))

    new = {
        'path': a.page, 'title': a.title, 'subject': a.subject, 'sub': a.sub,
        'desc': a.desc, 'pills': [p.strip() for p in a.pills.split(',') if p.strip()],
        'scale': a.scale, 'size': a.size, 'updated': a.updated,
    }
    replaced = False
    for i, e in enumerate(entries):
        if e['path'] == a.page:
            entries[i] = new
            replaced = True
            break
    if not replaced:
        entries.insert(0, new)
    # 更新过的那条排到最前
    entries.sort(key=lambda e: 0 if e['path'] == a.page else 1)
    html = html[:m.start()] + m.group(1) + '\n' + dump_entries(entries) + m.group(3) + html[m.end():]

    # 补学科筛选按钮
    cm = re.search(r'(<div class="chips"[^>]*>)(.*?)(</div>)', html, flags=re.S)
    if not cm:
        sys.exit('ERROR: cannot locate .chips block in index.html')
    chips = cm.group(2)
    have = set(re.findall(r'data-subject="([^"]*)"', chips))
    subjects = []
    for e in entries:
        if e['subject'] not in subjects:
            subjects.append(e['subject'])
    add = ''
    for s in subjects:
        if s and s not in have:
            add += ('\n      <button type="button" class="chip" data-subject="%s" '
                    'aria-pressed="false">%s<em>0</em></button>' % (s, s))
    if add:
        html = html[:cm.start(3)] + add + html[cm.start(3):]

    # 计数逻辑改为数据驱动（重复执行是幂等的）
    def brace_end(s, start):
        depth = 0
        for i in range(start, len(s)):
            if s[i] == '{':
                depth += 1
            elif s[i] == '}':
                depth -= 1
                if depth == 0:
                    return i + 1
        return -1

    fm = re.search(r'  function counts\(\)\s*\{', html)
    if not fm:
        sys.exit('ERROR: cannot locate function counts() in index.html')
    end = brace_end(html, fm.start() + html[fm.start():].index('{'))
    if end < 0:
        sys.exit('ERROR: unbalanced function counts()')
    html = html[:fm.start()] + COUNTS_JS + html[end:]

    if a.dry_run:
        print('[dry-run] would register %s (%s, %s)' % (a.page, a.subject, a.updated))
        print('entries=%d subjects=%s' % (len(entries), subjects))
        return
    write(a.index, html)
    print('updated %s' % a.index)
    print('entries=%d subjects=%s' % (len(entries), ','.join(subjects)))


if __name__ == '__main__':
    main()
