# -*- coding: utf-8 -*-
"""交付前结构校验：标签栈匹配、id 唯一、锚点存在、表格 colgroup 列宽与 fixed 布局。

用法：python check_html.py <页面.html> [<页面2.html> ...]
退出码 0 = 全部通过；非 0 = 有问题（会逐条列出）。
"""
import io
import re
import sys
from html.parser import HTMLParser

VOID = {'br', 'img', 'hr', 'meta', 'link', 'input', 'col', 'area', 'base',
        'source', 'track', 'wbr'}


class P(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.stack = []
        self.errs = []
        self.ids = []
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if 'id' in d:
            self.ids.append(d['id'])
        if tag == 'a' and d.get('href', '').startswith('#'):
            self.hrefs.append(d['href'][1:])
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        d = dict(attrs)
        if 'id' in d:
            self.ids.append(d['id'])
        if tag == 'a' and d.get('href', '').startswith('#'):
            self.hrefs.append(d['href'][1:])

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errs.append('extra </%s>' % tag)
            return
        if self.stack[-1] == tag:
            self.stack.pop()
            return
        if tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                bad = self.stack.pop()
                self.errs.append('unclosed <%s> before </%s>' % (bad, tag))
            if self.stack:
                self.stack.pop()
        else:
            self.errs.append('stray </%s>' % tag)


def check(path):
    with io.open(path, encoding='utf-8') as f:
        t = f.read()
    p = P()
    p.feed(t)
    p.close()
    problems = list(p.errs)
    if p.stack:
        problems.append('unclosed at EOF: ' + ','.join(p.stack))
    dup = sorted({i for i in p.ids if p.ids.count(i) > 1})
    if dup:
        problems.append('duplicate id: ' + ','.join(dup))
    ids = set(p.ids)
    miss = sorted({h for h in p.hrefs if h and h not in ids})
    if miss:
        problems.append('missing anchor: ' + ','.join(miss))
    tables = re.findall(r'<table([^>]*)>(.*?)</table>', t, flags=re.S)
    for k, (tagattr, tb) in enumerate(tables, 1):
        if '<colgroup>' not in tb:
            problems.append('table %d no colgroup' % k)
            continue
        cols = re.findall(r'style="width:\s*([0-9.]+)%"', tb.split('</colgroup>')[0])
        s = sum(float(c) for c in cols)
        if abs(s - 100) > 0.6:
            problems.append('table %d col width sum %.1f' % (k, s))
        if 'table-layout:fixed' not in tagattr.replace(' ', '') and \
           'table-layout: fixed' not in tagattr:
            problems.append('table %d not fixed layout' % k)
    # 单文件约束：不得引用外部 css / js / 媒体
    for m in re.findall(r'<link\b[^>]*rel="stylesheet"[^>]*>', t, flags=re.I):
        problems.append('external stylesheet: ' + m[:60])
    for m in re.findall(r'<script\b[^>]*\bsrc="[^"]*"', t, flags=re.I):
        problems.append('external script: ' + m[:60])
    for m in re.findall(r'<(?:img|iframe|video|audio|source)\b[^>]*\bsrc="(?!data:|#)[^"]*"',
                        t, flags=re.I):
        problems.append('external media: ' + m[:60])

    print(path.split('\\')[-1].split('/')[-1])
    print('  chars=%d tables=%d ids=%d problems=%d' % (len(t), len(tables), len(ids), len(problems)))
    for x in problems:
        print('   -', x)
    return len(problems)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('usage: python check_html.py <page.html> [...]')
    bad = 0
    for a in sys.argv[1:]:
        bad += check(a)
    print('TOTAL PROBLEMS', bad)
    sys.exit(1 if bad else 0)
