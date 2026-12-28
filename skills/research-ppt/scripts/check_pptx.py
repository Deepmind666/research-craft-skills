#!/usr/bin/env python3
"""Read-only, offline PPTX checks for external research presentations. No slide text is logged."""
import argparse
from collections import Counter
from pathlib import Path
import posixpath
import re
import sys
import unicodedata
from urllib.parse import unquote
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

QUESTION = re.compile(r'[?？]')
TABLE_STOP = re.compile(r'[。｡?？]|[.．](?=\s|$|[\u4e00-\u9fff])')
INTERNAL = re.compile(
    r'现场讲稿|演讲稿[：:]|讲解稿[：:]|专家追问|甲方(?:可能|会问|追问)|预[判想]问题|'
    r'内部(?:提示|口径|备答|使用)|备答|应对话术|模拟问答|可能的追问|如被问到|如果对方问|'
    r'^\s*(?:讲解稿|演讲稿|口播稿|技术解读|讲者提示|答疑准备|Q\s*&\s*A|问答|追问与回答|数据依据|来源清单)\s*(?:$|[：:])|'
    r'^\s*(?:[（(]?\d+[）).、]\s*)?(?:问|答|追问|回答|问题|解答|[QA])\s*\d*\s*[：:]', re.I | re.M)
NOTES_META = re.compile(
    r'(?:https?://|file://|(?:^|[\s（(：:])(?:~/|\.{1,2}/|[a-z]:[\\/])|/(?:Users|home|mnt|Volumes|tmp|var|opt)/)|'
    r'第\s*\d+\s*页|(?:PPT\s*页码|代码路径|数据依据|源文件|数据来源|参考文件)\s*[:：]|'
    r'\b[\w-]+(?:/[\w.-]+)*\.(?:py|cpp|cc|mjs|ipynb|csv|xlsx|jsonl?|zip|html?)\b', re.I | re.M)


def xml(z, name):
    return ET.fromstring(z.read(name))


def relationships(z, part):
    folder, name = posixpath.split(part)
    rels = posixpath.join(folder, '_rels', name + '.rels')
    if rels not in z.NameToInfo:
        return {}
    out = {}
    for rel in xml(z, rels):
        if rel.get('TargetMode') == 'External':
            continue
        target = posixpath.normpath(posixpath.join(folder, unquote(rel.attrib['Target']))).lstrip('/')
        out[rel.attrib['Id']] = (rel.attrib['Type'].rsplit('/', 1)[-1], target)
    return out


def ordered_slides(z):
    part = 'ppt/presentation.xml'
    rels = relationships(z, part)
    ids = xml(z, part).findall('./{*}sldIdLst/{*}sldId')
    if not ids:
        raise ValueError('未找到幻灯片列表')
    for node in ids:
        rid = next((v for k, v in node.attrib.items() if k.endswith('}id')), None)
        if rid not in rels or rels[rid][0] != 'slide':
            raise ValueError('幻灯片引用缺失')
        yield rels[rid][1]


def text(root):
    # Join adjacent font/color runs before matching; keep separate paragraphs separate.
    lines = []
    for p in root.findall('.//{*}p'):
        chunks = []
        for node in p.iter():
            tag = node.tag.rsplit('}', 1)[-1]
            if tag == 't':
                chunks.append(node.text or '')
            elif tag == 'br':
                chunks.append('\n')
        lines.append(''.join(chunks))
    return '\n'.join(lines).strip()


def get_notes(z, slide):
    names = [name for kind, name in relationships(z, slide).values() if kind == 'notesSlide']
    if not names:
        return '', ''
    if len(names) != 1:
        raise ValueError('同一页存在多份备注引用')
    root = xml(z, names[0])
    native, other = [], []
    for sp in root.findall('.//{*}sp'):
        ph = sp.find('./{*}nvSpPr/{*}nvPr/{*}ph')
        kind = ph.get('type') if ph is not None else None
        if kind in {'sldImg', 'sldNum', 'hdr', 'ftr', 'dt'}:
            continue
        (native if kind == 'body' else other).append(text(sp))
    return '\n'.join(native).strip(), '\n'.join(other).strip()


def compact(s):
    return ''.join(unicodedata.normalize('NFKC', s).casefold().split())


def compare_parts(new, path):
    # Compare uncompressed bytes, ignoring Office's bookkeeping and the notes themselves.
    def parts(z):
        return {n for n in z.namelist() if not n.endswith('/') and not n.startswith(
            ('docProps/', 'ppt/notesSlides/', 'ppt/notesMasters/'))}
    with ZipFile(path) as old:
        a, b = parts(new), parts(old)
        return len(a ^ b) + sum(new.read(n) != old.read(n) for n in a & b)


# Numeric anchors are weak signals: notes may include a calculation or explain an image.
NUMBER = re.compile(r'(?<![\d.])\d+(?:,\d{3})*(?:\.\d+)?(?:[%‰])?(?!\d)')


def numbers(value):
    normalized = unicodedata.normalize('NFKC', value)
    return {m.replace(',', '') for m in NUMBER.findall(normalized)}


def chart_anchors(z, slide):
    # Use only cached values embedded in this archive; never open linked workbooks.
    values = []
    for kind, target in relationships(z, slide).values():
        if kind == 'chart' and target in z.NameToInfo:
            root = xml(z, target)
            values.extend(p.text or '' for p in root.findall('.//{*}pt/{*}v'))
    return '\n'.join(values)


def alignment(pages):
    visible = [(n, numbers(body), notes) for n, body, notes, hidden in pages if not hidden]
    seen = {}
    for index, (n, anchors, notes) in enumerate(visible):
        if not compact(notes):
            continue
        key = compact(notes)
        if key in seen:
            yield f'第 {n} 页：与第 {seen[key]} 页备注相同，复核是否沿用了旧稿'
        else:
            seen[key] = n
        unmatched = numbers(notes) - anchors
        for j in (index - 1, index + 1):
            if 0 <= j < len(visible):
                other, other_anchors, _ = visible[j]
                hits = unmatched & other_anchors
                if hits:
                    yield (f'第 {n} 页：备注有 {len(hits)} 个数值在本页原生文字和图表缓存中未找到，'
                           f'但出现在第 {other} 页，复核图内数字、推算或错页')


def audit(args):
    pages = []
    errors, warnings, counts = [], [], Counter()
    excluded = [compact(s) for s in args.exclude if compact(s)]
    with ZipFile(args.file) as z:
        slides = list(ordered_slides(z))
        for number, part in enumerate(slides, 1):
            label = '第 %d 页：' % number
            root = xml(z, part)
            body = text(root)
            notes, extra = get_notes(z, part)
            hidden = root.get('show', '1').lower() in ('0', 'false', 'off')
            if args.align:
                pages.append((number, body + '\n' + chart_anchors(z, part), notes, hidden))
            if hidden:
                warnings.append(label + '隐藏页，放映会跳过')
            if compact(notes):
                counts['notes'] += 1
            elif args.notes == 'required':
                errors.append(label + '缺少原生演讲者备注')
            if extra:
                warnings.append(label + '备注区域另有非正文文本框')
            for kind, value in [('正文', body), ('备注', notes + '\n' + extra)]:
                if args.profile == 'meeting' and QUESTION.search(value):
                    errors.append(label + kind + '含问号（严格例会规则）')
                if INTERNAL.search(value):
                    (errors if args.profile == 'meeting' else warnings).append(
                        label + kind + '含讲稿、问答或内部提示标记，核对是否与受众和用途相符')
                if kind == '备注' and NOTES_META.search(value):
                    (errors if args.profile == 'meeting' else warnings).append(
                        label + '备注疑含来源索引、页码、链接或文件路径，核对是否适当')
                if excluded and any(term in compact(value) for term in excluded):
                    errors.append(label + kind + '命中排除词')
            for i, table in enumerate(root.findall('.//{*}tbl'), 1):
                counts['tables'] += 1
                for r, row in enumerate(table.findall('./{*}tr'), 1):
                    for c, cell in enumerate(row.findall('./{*}tc'), 1):
                        if args.profile == 'meeting' and TABLE_STOP.search(text(cell)):
                            errors.append(label + '表 %d 第 %d 行第 %d 列含句号或问号（严格例会规则）' % (i, r, c))
        if any(re.match(r'ppt/(?:comments|threadedComments)/.*\.xml$', n, re.I) for n in z.namelist()):
            warnings.append('检测到批注文件，需逐条核对可见内容')
        if args.align:
            warnings.extend(alignment(pages))
        if args.notes_only_against:
            delta = compare_parts(z, args.notes_only_against)
            if delta:
                errors.append('备注及文档属性以外另有 %d 个部件变化，需核对另存、引用或页面变更' % delta)
            else:
                print('对照：除备注和文档属性外，其他文件部件逐字节一致')
    print(f'检查模式: {args.profile}; 备注: {args.notes}')
    print('原生备注 {}/{} 页，原生表格 {} 张；文本或结构标记 {} 项，人工复核 {} 项'.format(
          counts['notes'], len(slides), counts['tables'], len(errors), len(warnings)))
    for message in errors:
        print('[检查]', message)
    for message in warnings:
        print('[复核]', message)
    return int(bool(errors))


def main():
    parser = argparse.ArgumentParser(description='只读检查原生正文、表格、备注及隐藏页；不检查图片内文字、事实或视觉布局。')
    parser.add_argument('file', type=Path)
    parser.add_argument('--profile', choices=('general', 'meeting'), default='general',
                        help='general 允许完整句子、提问与正式引用；meeting 采用严格例会短句规范')
    parser.add_argument('--notes', choices=('required', 'optional'), default='required',
                        help='默认要求原生备注；明确不需要讲稿时可设 optional')
    parser.add_argument('--align', action='store_true', help='复核可见页的重复备注和邻页数字，不输出原文')
    parser.add_argument('--exclude', action='append', default=[], help='排除词，可多次使用；忽略空白和大小写')
    parser.add_argument('--notes-only-against', type=Path, help='只改备注时，对照原稿的非备注部件')
    try:
        return audit(parser.parse_args())
    except (OSError, BadZipFile, ET.ParseError, ValueError, KeyError, RuntimeError) as exc:
        print('无法完成检查：%s' % exc, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
