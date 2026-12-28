#!/usr/bin/env python3
"""Read-only PPTX style inventory. Reports explicit XML values, not rendered styles."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from xml.etree.ElementTree import ParseError
from zipfile import ZipFile, BadZipFile

from check_pptx import ordered_slides, relationships, xml


def local(tag):
    return tag.rsplit('}', 1)[-1]


def names(part, root):
    return root.find('./{*}cSld').get('name', '') if root.find('./{*}cSld') is not None else ''


def style(root):
    fonts, sizes, colors, fills, objects = (Counter() for _ in range(5))
    for e in root.iter():
        kind = local(e.tag)
        if kind in {'rPr', 'defRPr', 'endParaRPr', 'font', 'bodyPr'}:
            if e.get('sz'):
                try:
                    sizes[format(float(e.get('sz')) / 100, 'g')] += 1
                except ValueError:
                    pass
        if kind in {'latin', 'ea', 'cs'} and e.get('typeface'):
            fonts[e.get('typeface')] += 1
        if kind in {'srgbClr', 'schemeClr', 'prstClr', 'sysClr'}:
            value = e.get('val')
            if value:
                colors[('theme:' if kind == 'schemeClr' else '') + value] += 1
        if kind in {'gradFill', 'solidFill', 'pattFill', 'noFill', 'blipFill'}:
            fills[kind] += 1
        if kind in {'sp', 'pic', 'graphicFrame', 'cxnSp', 'grpSp'}:
            objects[kind] += 1
    return {
        'explicit_font_mentions': dict(fonts.most_common()),
        'explicit_font_pt_mentions': dict(sizes.most_common()),
        'explicit_color_mentions': dict(colors.most_common(18)),
        'fill_mentions': dict(fills),
        'object_counts': dict(objects),
    }


def themes(z):
    result = []
    for part in sorted(n for n in z.namelist() if re.fullmatch(r'ppt/theme/theme\d+\.xml', n)):
        r = xml(z, part)
        colors = {}
        for e in r.findall('./{*}themeElements/{*}clrScheme/*'):
            value = next((child.get('val') or child.get('lastClr') for child in e
                          if child.get('val') or child.get('lastClr')), None)
            if value:
                colors[local(e.tag)] = value
        fonts = {}
        for category in ('majorFont', 'minorFont'):
            for script in ('latin', 'ea', 'cs'):
                elem = r.find('./{*}themeElements/{*}fontScheme/{*}' + category + '/{*}' + script)
                if elem is not None and elem.get('typeface'):
                    fonts[category + ':' + script] = elem.get('typeface')
        result.append({'part': part, 'color_scheme': colors, 'font_scheme': fonts})
    return result


def inspect(path):
    with ZipFile(path) as z:
        pres = xml(z, 'ppt/presentation.xml')
        size = pres.find('./{*}sldSz')
        if size is None:
            raise ValueError('Missing presentation canvas size')
        cx, cy = int(size.get('cx')), int(size.get('cy'))
        if cx <= 0 or cy <= 0:
            raise ValueError('Invalid presentation canvas size')
        items, global_fonts, global_sizes = [], Counter(), Counter()
        for idx, part in enumerate(ordered_slides(z), 1):
            root = xml(z, part)
            rels = relationships(z, part)
            layout = next((target for kind, target in rels.values() if kind == 'slideLayout'), None)
            data = style(root)
            global_fonts.update(data['explicit_font_mentions'])
            global_sizes.update(data['explicit_font_pt_mentions'])
            items.append({
                'number': idx, 'part': part, 'layout': layout,
                'hidden': root.get('show', '1').lower() in ('0', 'false', 'off'),
                'chart_count': sum(k == 'chart' for k, _ in rels.values()),
                'has_notes_part': any(k == 'notesSlide' for k, _ in rels.values()),
                **data,
            })
        layout_parts = sorted(n for n in z.namelist()
                              if re.fullmatch(r'ppt/slideLayouts/slideLayout\d+\.xml', n))
        master_parts = sorted(n for n in z.namelist()
                              if re.fullmatch(r'ppt/slideMasters/slideMaster\d+\.xml', n))
        layouts, masters = [], []
        for part in layout_parts + master_parts:
            root = xml(z, part)
            data = {
                'part': part,
                'name': names(part, root),
                'type': root.get('type', ''),
                'background_present': root.find('./{*}cSld/{*}bg') is not None,
                **style(root),
            }
            rels = relationships(z, part)
            for key in ('slideMaster', 'theme'):
                target = next((target for typ, target in rels.values() if typ == key), None)
                if target:
                    data[key] = target
            (layouts if part.startswith('ppt/slideLayouts/') else masters).append(data)
        return {
            'canvas': {'width_inches': round(cx / 914400, 4),
                       'height_inches': round(cy / 914400, 4), 'aspect': round(cx / cy, 5)},
            'slides': len(items),
            'master_count': len(masters), 'layout_count': len(layouts),
            'slide_explicit_fonts': dict(global_fonts.most_common()),
            'slide_explicit_font_pt': dict(global_sizes.most_common()),
            'themes': themes(z), 'masters': masters, 'layouts': layouts,
            'per_slide': items,
            'limit': 'Explicit OOXML references and declarations only; inherited and substituted typefaces, gradients, shapes, backgrounds, overflow, optical alignment and actual appearance require rendering.',
        }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('pptx', type=Path)
    p.add_argument('--json', action='store_true', help='Emit JSON inventory (no slide text)')
    args = p.parse_args()
    try:
        d = inspect(args.pptx)
    except (BadZipFile, OSError, ValueError, KeyError, ParseError, OverflowError) as exc:
        print(f'Cannot inspect PPTX: {type(exc).__name__}: {exc}', file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(d, ensure_ascii=False, indent=2))
    else:
        c = d['canvas']
        print(f"Canvas {c['width_inches']} × {c['height_inches']} in; "
              f"{d['slides']} slides, {d['master_count']} masters, {d['layout_count']} layouts")
        print('Slide explicit font mentions:', d['slide_explicit_fonts'])
        print('Slide explicit font sizes:', d['slide_explicit_font_pt'])
        for s in d['per_slide']:
            print(f"Slide {s['number']:02}: layout={s['layout']} charts={s['chart_count']} "
                  f"notes={s['has_notes_part']} fonts={s['explicit_font_mentions']} "
                  f"pt={s['explicit_font_pt_mentions']}")
        print(d['limit'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
