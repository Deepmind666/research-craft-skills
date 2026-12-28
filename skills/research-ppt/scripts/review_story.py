#!/usr/bin/env python3
"""Inspect *every* slide in presentation order. All matches require human review."""
import argparse
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from zipfile import ZipFile, BadZipFile
from xml.etree.ElementTree import ParseError
from check_pptx import ordered_slides, get_notes, xml, text, compact

NUM = re.compile(r'(?<![A-Za-z0-9])\d+(?:,\d{3})*(?:\.\d+)?(?:[%‰])?')
ANCHOR = re.compile(r'(?:请求|样本|查询|记录|工单|任务|案例|试件)\s*(?:编号|号|#)?\s*(\d+)(?![\d.条个项次])')
END = re.compile(r'[。？！?!；;]$|(?<!\.)\.$')
PLAN = re.compile(r'下一步|下阶段|接下来|后续工作|优先核对|要先核对|要核对|拟开展|计划补')
INTRO = re.compile(r'^(?:下面|本页|这里|接下来|我们将|本次将|先看|介绍|展示|对比一下|分析一下)')
CASE = re.compile(r'^(?:以|例如|比如|请求\s*\d|样本\s*\d|查询\s*\d|案例\s*\d)')
GENERIC = re.compile(r'具有重要意义|提供有力支撑|为.{1,16}提供依据|有一定的?差异|进一步优化|取得了?良好效果')
def short(t):
    return re.sub(r'\s+', ' ', t).strip()

def extract(root, height):
    """Prefer meaningful role names. Fall back to wide text in top/bottom bands."""
    title = lead = conclusion = ''
    top, bottom, headings = [], [], []
    for sp in root.findall('./{*}cSld/{*}spTree/{*}sp'):
        v = short(text(sp))
        if not v:
            continue
        prop = sp.find('./{*}nvSpPr/{*}cNvPr')
        name = prop.get('name','').lower() if prop is not None else ''
        ph = sp.find('./{*}nvSpPr/{*}nvPr/{*}ph')
        role = ph.get('type','') if ph is not None else ''
        if name in ('title','页标题') or role in ('title','ctrTitle'):
            title = v
        elif name in ('subtitle','引领句','要点') or role=='subTitle':
            lead = v
        elif name in ('conclusion','阶段总结','页面结论','实验结论','结论栏','总结句'):
            conclusion = v
        else:
            off = sp.find('./{*}spPr/{*}xfrm/{*}off')
            if off is not None:
                y = int(off.get('y')) / height
                if len(v) >= 4 and 0 <= y < .075:
                    headings.append((y, v))
                if len(v) >= 12:
                    if .075 <= y <= .17: top.append(v)
                    if .80 <= y <= .94: bottom.append(v)
    fallback = min(headings, key=lambda item: (item[0], -len(item[1])))[1] if headings else ''
    return title or fallback, lead or max(top,key=len,default=''), conclusion or max(bottom,key=len,default='')

def flags(title, lead, conclusion, notes, body):
    if not lead and not conclusion:
        yield '未定位引领或总结，按页面用途人工看图'
    main = re.sub(r'^.{1,9}[：:]\s*','',lead)
    if INTRO.search(main): yield '引领句可能只预告讲解动作'
    if main and conclusion and SequenceMatcher(None,compact(main),compact(conclusion)).ratio()>.72:
        yield '引领和总结相近，核对底部是否解释了证据'
    if not re.search(r'安排|下一步|计划|展望|后续工作',title) and PLAN.search(conclusion):
        yield '底部疑似提前写了工作计划'
    pairs = re.findall(r'\d+(?:\.\d+)?\s*(?:ms|μs|ms/token|s\b|毫秒|秒|%|个百分点)',conclusion)
    if (len(NUM.findall(conclusion))>=3 or CASE.search(conclusion)
            or (len(pairs)>=2 and re.search('平均|高估|低估|其中|实测|误差',conclusion))):
        yield '底部疑似只报数字或单例，查看去掉数字后还剩什么'
    if GENERIC.search(conclusion): yield '底部可能可套用到其他页'
    if any(END.search(t) for t in (title,lead,conclusion)):
        yield '核对标题或重点栏末尾标点'
    if any(x not in NUM.findall(body) for x in ANCHOR.findall(notes)):
        yield '备注中有编号未见于可见原生文字，检查图中是否有定位标记'
    if len(notes)>180 and '\n' not in notes.strip(): yield '长备注未分段'
    if len(notes.splitlines())>=9 and sum(0<len(x.strip())<16 for x in notes.splitlines())>=6:
        yield '备注可能过于零碎，按意思分段'

def run(path, outline):
    count = Counter()
    with ZipFile(path) as z:
        height = int(xml(z,'ppt/presentation.xml').find('./{*}sldSz').get('cy'))
        for i, part in enumerate(ordered_slides(z),1):
            root = xml(z,part)
            title,lead,summary = extract(root,height)
            note = get_notes(z,part)[0]
            count['页']+=1
            for label,value in [('标题',title),('引领候选',lead),('结论候选',summary)]:
                if value: count[label]+=1
            if outline:
                print(f'\n[{i:02}] {title or "—"}\n引领  {lead or "—"}\n结论  {summary or "—"}\n备注开头  {short(note).split("。")[0][:100]}')
            for flag in flags(title,lead,summary,note,text(root)):
                print(f'[复核 {i:02}] {flag}')
                count['提示']+=1
    print('，'.join(f'{k} {count[k]}' for k in ('页','标题','引领候选','结论候选','提示')))
    print('只读启发式提示，未识别组合、图像、母版中的文字。还需核对放映画面、证据和因果。')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pptx')
    p.add_argument('--outline',action='store_true',help='在本地输出私有逐页提纲')
    args=p.parse_args()
    try:
        run(args.pptx,args.outline)
    except (BadZipFile,OSError,ParseError,KeyError,ValueError,AttributeError,ZeroDivisionError,TypeError,RuntimeError) as e:
        print(f'文件检查失败 {type(e).__name__}',file=sys.stderr)
        sys.exit(2)
