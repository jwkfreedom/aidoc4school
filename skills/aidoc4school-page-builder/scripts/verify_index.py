# -*- coding: utf-8 -*-
"""登记后自检 index.html：FILES 路径是否为相对路径且文件存在；渲染后的卡片数、学科计数、页脚。

用法：python verify_index.py [index.html 路径]
依赖本机 Edge（无头模式执行页面脚本后再读 DOM）。
"""
import io
import os
import re
import subprocess
import sys

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'


def main():
    p = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else r'D:\github\aidoc4school\index.html')
    root = os.path.dirname(p)
    t = io.open(p, encoding='utf-8').read()

    m = re.search(r'var FILES = \[(.*?)\n  \];', t, flags=re.S)
    paths = re.findall(r'path: "([^"]+)"', m.group(1)) if m else []
    bad = [x for x in paths if os.path.isabs(x) or x.startswith('file:') or '\\' in x]
    miss = [x for x in paths if not os.path.isfile(os.path.join(root, x))]

    dom = subprocess.run(
        [EDGE, '--headless', '--disable-gpu', '--virtual-time-budget=3000',
         '--dump-dom', 'file:///' + p.replace('\\', '/')],
        capture_output=True, timeout=120).stdout.decode('utf-8', 'replace')

    cards = dom.count('class="card"') - 1          # 减去脚本源码里的一处
    chips = re.findall(r'data-subject="([^"]+)"[^>]*>[^<]*<em[^>]*>(\d+)</em>', dom)
    total = re.search(r'id="totalCount">(\d+)', dom)
    foot = re.search(r'id="footStamp">([^<]*)', dom)

    print('FILES 条数：%d' % len(paths))
    print('绝对/反斜杠路径：%s' % (bad or '无'))
    print('文件不存在：%s' % (miss or '无'))
    print('渲染卡片数：%d' % cards)
    print('筛选按钮计数：%s' % ', '.join('%s=%s' % c for c in chips))
    print('totalCount：%s' % (total.group(1) if total else 'MISSING'))
    print('footStamp：%s' % (foot.group(1) if foot else 'MISSING'))

    ok = (not bad) and (not miss) and total and str(len(paths)) == total.group(1) \
        and cards == len(paths)
    print('RESULT', 'OK' if ok else 'CHECK FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
