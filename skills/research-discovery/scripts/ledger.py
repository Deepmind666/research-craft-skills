#!/usr/bin/env python3
"""Opt-in local research ledger. Python 3.9+, standard library only."""
import argparse
from contextlib import closing
import datetime
import ipaddress
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from urllib.parse import urlsplit

LEAD = 'id rev area question state public local'.split()
FIELDS = LEAD + 'mechanism prediction rival test stop next'.split()
EXTRA = 'probe ablation confirm'.split()
STATES = '线索 待证 小试 扩验 暂停 淘汰'.split()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def validate(r):
    require(isinstance(r, dict) and set(r) <= set(FIELDS + EXTRA), '字段非法，见 template')
    keys = LEAD if r.get('state') == '线索' else FIELDS
    for k in keys:
        require(k in r and (k in ('public', 'rev') or filled(r[k])), '缺少 ' + k)
    for k in set(r) - {'rev', 'public'}:
        require(isinstance(r[k], str), '需文本字段 ' + k)
    for k in FIELDS:
        r.setdefault(k, '')
    require(re.fullmatch(r'[A-Za-z0-9_-]{1,64}', r['id']), 'ID 使用字母数字、下划线或连字符')
    require(type(r['rev']) is int and r['rev'] >= 0, 'rev 应为非负整数')
    require(r['state'] in STATES and isinstance(r['public'], list), '状态或 public 非法')
    for item in r['public']:
        require(isinstance(item, dict) and set(item) == {'url', 'where', 'covers', 'delta'}
                and all(map(filled, item.values())), '公开先例需 url/where/covers/delta')
        u = urlsplit(item['url'])
        require(u.scheme in ('http', 'https') and u.hostname and u.username is None
                and u.hostname.rstrip('.') != 'localhost', '请使用公开网址')
        try:
            address = ipaddress.ip_address(u.hostname)
        except ValueError:
            pass  # Domain names are not resolved or verified.
        else:
            require(address.is_global, '请使用公开网址')
    if r['state'] in ('小试', '扩验'):
        require(r['public'], '小试及扩验需已核原文')
    if r['state'] == '扩验':
        for k in EXTRA:
            require(filled(r.get(k)), '扩验缺少 ' + k)
    return r


def key(record):
    mechanism = re.sub(r'\W+', '', record['mechanism'].casefold())
    if mechanism:
        return 'mechanism', mechanism
    return 'question', record['area'].strip().casefold(), record['question'].strip().casefold()


def save(path, record):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with closing(sqlite3.connect(path, timeout=10)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('CREATE TABLE IF NOT EXISTS events '
                   '(id TEXT,rev INTEGER,stamp TEXT,payload TEXT,PRIMARY KEY(id,rev))')
        rows = db.execute('SELECT id,payload FROM events JOIN '
                          '(SELECT id, MAX(rev) AS rev FROM events GROUP BY id) USING(id,rev)')
        rev = 0
        for other_id, payload in rows:
            previous = json.loads(payload)
            if other_id == record['id']:
                rev = previous['rev']
            else:
                require(key(previous) != key(record), '机制或线索重复，请核对 ' + other_id)
        require(record['rev'] == rev, '版本冲突：先 show 再合并')
        record['rev'] += 1
        stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
        db.execute('INSERT INTO events VALUES (?,?,?,?)',
                   (record['id'], record['rev'], stamp, json.dumps(record, ensure_ascii=False)))
    print(record['id'], record['rev'], record['state'])


def read(path, cmd, arg):
    if not path.is_file():
        require(cmd == 'list', '尚无记录')
        print('暂无记录')
        return
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as db:
        rows = db.execute('SELECT id,stamp,payload FROM events ORDER BY rowid DESC')
        seen = set()
        for ident, stamp, payload in rows:
            if cmd != 'list' and arg != ident:
                continue
            if cmd != 'history' and ident in seen:
                continue
            seen.add(ident)
            r = json.loads(payload)
            if cmd == 'list':
                if not arg or arg.casefold() in payload.casefold():
                    print(ident, 'r' + str(r['rev']), r['area'], r['state'], r['question'], '|', r['mechanism'])
            elif cmd == 'show':
                print(json.dumps(r, ensure_ascii=False, indent=2))
            else:
                print(stamp, payload)
        require(cmd == 'list' or seen, '找不到该 ID')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cmd', choices=['list', 'show', 'history', 'template', 'check', 'save'])
    parser.add_argument('arg', nargs='?')
    args = parser.parse_args()
    cmd, arg = args.cmd, args.arg
    if cmd == 'template':
        require(arg in (None, 'lead'), '用 template 或 template lead')
        fields = LEAD if arg == 'lead' else FIELDS
        print(json.dumps(dict(dict.fromkeys(fields, ''), rev=0, state='线索', public=[]),
                         ensure_ascii=False, indent=2))
        return
    require(cmd == 'list' or arg, '缺少 ID 或 JSON 文件路径')
    if cmd in ('check', 'save'):
        record = validate(json.loads(sys.stdin.read() if arg == '-' else Path(arg).read_text(encoding='utf-8')))
        if cmd == 'check':
            print('格式通过，内容和来源仍需人工核验')
            return
    base = os.getenv('RESEARCH_DISCOVERY_HOME', '').strip()
    require(base, '先将 RESEARCH_DISCOVERY_HOME 设为独立的私有台账目录')
    path = Path(base).expanduser().resolve() / 'index.sqlite3'
    if cmd == 'save':
        save(path, record)
    else:
        read(path, cmd, arg)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as exc:
        sys.exit(str(exc))
