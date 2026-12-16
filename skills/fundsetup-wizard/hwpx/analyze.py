"""HWPX structure analyzer. usage: python -X utf8 -I analyze.py <file.hwpx> [--dump]
Prints JSON: tables (all, incl. nested) with rowCnt/colCnt/cell count, paragraph text runs,
blue-colored text (guide text), fonts/heights used by text.
"""
import sys, zipfile, re, json
import xml.etree.ElementTree as ET

HP = '{http://www.hancom.co.kr/hwpml/2011/paragraph}'
HH = '{http://www.hancom.co.kr/hwpml/2011/head}'


def is_blue(c):
    if not c or not re.fullmatch(r'#[0-9A-Fa-f]{6}', c):
        return False
    r, g, b = int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)
    return b >= 0x80 and b - max(r, g) >= 0x40


def analyze(path):
    z = zipfile.ZipFile(path)
    head = ET.fromstring(z.read('Contents/header.xml'))
    fonts = {}
    for ff in head.iter(HH + 'fontface'):
        if ff.get('lang') == 'HANGUL':
            for f in ff.iter(HH + 'font'):
                fonts[f.get('id')] = f.get('face')
    cpr = {}
    for c in head.iter(HH + 'charPr'):
        fr = c.find(HH + 'fontRef')
        cpr[c.get('id')] = {'h': int(c.get('height')), 'color': c.get('textColor'),
                            'font': fonts.get(fr.get('hangul')) if fr is not None else None}
    secs = sorted(n for n in z.namelist() if re.fullmatch(r'Contents/section\d+\.xml', n))
    tables, runs = [], []
    for s in secs:
        root = ET.fromstring(z.read(s))
        for t in root.iter(HP + 'tbl'):
            cells = list(t.iter(HP + 'tc'))
            tables.append((int(t.get('rowCnt')), int(t.get('colCnt')), len(cells)))
        for r in root.iter(HP + 'run'):
            txt = ''.join((e.text or '') for e in r.findall(HP + 't'))
            if txt.strip():
                runs.append((r.get('charPrIDRef'), txt))
    blue = [(i, t) for i, t in runs if is_blue(cpr.get(i, {}).get('color'))]
    fontset = {}
    for i, t in runs:
        c = cpr.get(i, {})
        k = '%s/%s' % (c.get('font'), c.get('h'))
        fontset[k] = fontset.get(k, 0) + len(t)
    alltext = '\n'.join(t for _, t in runs)
    return {'file': path, 'sections': len(secs), 'tables_all': len(tables), 'table_shapes': tables,
            'runs': len(runs), 'chars': len(alltext), 'blue_runs': len(blue),
            'blue_chars': sum(len(t) for _, t in blue), 'font_height_chars': fontset,
            'files': sorted(z.namelist()), '_runs': runs, '_cpr': cpr, '_blue': blue}


if __name__ == '__main__':
    a = analyze(sys.argv[1])
    if '--dump' in sys.argv:
        for i, t in a['_runs']:
            c = a['_cpr'].get(i, {})
            print('%s|%s|%s|%s| %s' % (i, c.get('font'), c.get('h'), c.get('color'), t[:120]))
    else:
        print(json.dumps({k: v for k, v in a.items() if not k.startswith('_')}, ensure_ascii=False))
