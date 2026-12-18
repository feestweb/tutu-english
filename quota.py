#!/usr/bin/env python3
"""用法: python3 quota.py  -> 按额度台账.md 计算每个账号近7天已用条数/秒数与预计释放时间"""
import re, datetime, collections, pathlib
rows=[]
for line in pathlib.Path(__file__).with_name('额度台账.md').read_text().splitlines():
    m=re.match(r'\| (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) \| ([^|]+) \| ([^|]+) \| (\d+) \|',line)
    if m: rows.append((datetime.datetime.strptime(m.group(1),'%Y-%m-%d %H:%M'),m.group(2).strip(),int(m.group(4))))
now=datetime.datetime.now(); by=collections.defaultdict(list)
for t,a,s in rows:
    if now-t<datetime.timedelta(days=7): by[a].append((t,s))
for a,v in by.items():
    print(f"{a}: 近7天 {len(v)} 条 / {sum(s for _,s in v)} 秒", "已达上限" if len(v)>=9 or sum(s for _,s in v)>=120 else "还有额度",
          "| 最早释放:", (min(t for t,_ in v)+datetime.timedelta(days=7)).strftime('%m-%d %H:%M'))
if not by: print('近7天无记录，所有账号额度应已恢复')
