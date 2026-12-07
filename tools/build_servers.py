# -*- coding: utf-8 -*-
"""从 tools/servers.json + tools/server_template.html 生成 server-N.html。

用法：
    python3 tools/build_servers.py           # 重新生成 5 个分服页
    python3 tools/build_servers.py --check   # 只校验仓库里的 html 与 json 是否一致

改分服内容只改 tools/servers.json，不要手改 server-N.html（CI 会校验）。
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TPL = os.path.join(HERE, 'server_template.html')
DATA = os.path.join(HERE, 'servers.json')

PH = re.compile(r'\{\{(\w+)\}\}')


def render(tpl, item):
    missing = []

    def rep(m):
        k = m.group(1)
        if k not in item:
            missing.append(k)
            return m.group(0)
        return item[k]

    out = PH.sub(rep, tpl)
    if missing:
        raise SystemExit('servers.json 缺少字段: %s（文件 %s）' % (', '.join(missing), item.get('file')))
    return out


def main():
    check = '--check' in sys.argv
    tpl = io.open(TPL, encoding='utf-8', newline='').read()
    data = json.loads(io.open(DATA, encoding='utf-8').read())
    bad = []
    for item in data['servers']:
        name = item['file']
        want = render(tpl, item)
        path = os.path.join(ROOT, name)
        if check:
            have = io.open(path, encoding='utf-8', newline='').read() if os.path.isfile(path) else None
            if have != want:
                bad.append(name)
        else:
            io.open(path, 'w', encoding='utf-8', newline='').write(want)
            print('已生成', name, len(want), '字符')
    if check:
        if bad:
            print('以下页面与 tools/servers.json 不一致：' + ', '.join(bad))
            print('请改 tools/servers.json 后运行 python3 tools/build_servers.py 重新生成，不要手改 html。')
            return 1
        print('分服页与 servers.json 一致')
    return 0


if __name__ == '__main__':
    sys.exit(main())
