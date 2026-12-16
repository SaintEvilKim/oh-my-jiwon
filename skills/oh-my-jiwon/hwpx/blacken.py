"""Recolor filled text in an HWPX to black, keeping font and size.

usage: python -X utf8 -I blacken.py <in.hwpx> <fills.json> <out.hwpx>

fills.json: {"fills": [{"find": "<text of a filled run>"},
                       {"find": "<text of a run to overwrite>", "text": "<new text>"}]}
- "find" must occur exactly once in the section XML (escaped form), inside an <hp:t>.
- The innermost <hp:run> holding it is re-pointed to a copy of its charPr whose
  textColor is #000000 and italic is off (one copy per source charPr). Other runs and
  styles are untouched.
- If the run's charPr is already #000000 and not italic, nothing is changed for that entry.
- With "text": the run's <hp:t> content is replaced (line breaks dropped) and the
  paragraph's cached <hp:linesegarray> is removed so the viewer re-lays it out.
Standard library only. The XML is edited as text so every other byte stays as it was.
"""
import sys, json, re, zipfile
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

BLACK = '#000000'


def recolor(in_path, fills, out_path):
    z = zipfile.ZipFile(in_path)
    data = {i.filename: z.read(i.filename) for i in z.infolist()}
    head = data['Contents/header.xml'].decode('utf-8')
    secs = sorted(n for n in data if re.fullmatch(r'Contents/section\d+\.xml', n))
    xml = {n: data[n].decode('utf-8') for n in secs}

    cpr = {m.group(1): m for m in re.finditer(r'<hh:charPr id="(\d+)".*?</hh:charPr>', head, re.S)}
    next_id = max(int(k) for k in cpr) + 1
    clones, new_cpr, report = {}, [], []

    for f in fills:
        key = escape(f['find'])
        hits = [(n, m.start()) for n in secs for m in re.finditer(re.escape(key), xml[n])]
        if len(hits) != 1:
            raise SystemExit('find must match once: %r matched %d' % (f['find'], len(hits)))
        n, pos = hits[0]
        s = xml[n]
        rs = s.rfind('<hp:run ', 0, pos)
        re_ = s.find('</hp:run>', pos)
        if rs < 0 or '</hp:run>' in s[rs:pos] or s.rfind('<hp:t>', rs, pos) < 0 or s.rfind('</hp:t>', rs, pos) > s.rfind('<hp:t>', rs, pos):
            raise SystemExit('not inside a text run: %r' % f['find'])
        tag_end = s.index('>', rs) + 1
        tag = s[rs:tag_end]
        src = re.search(r'charPrIDRef="(\d+)"', tag).group(1)
        body = s[tag_end:re_]
        color = re.search(r'textColor="([^"]*)"', cpr[src].group(0)).group(1)
        entry = {'find': f['find'], 'section': n, 'charPr': src, 'color': color}

        if 'text' in f:
            if body.count('<hp:t>') != 1 or '<hp:ctrl' in body:
                raise SystemExit('overwrite needs a run with a single <hp:t>: %r' % f['find'])
            body = '<hp:t>%s</hp:t>' % escape(f['text'])
            entry['text'] = f['text']

        italic = '<hh:italic/>' in cpr[src].group(0)
        entry['italic'] = italic
        if color.upper() != BLACK or italic:
            if src not in clones:
                old = cpr[src].group(0)
                nid = str(next_id); next_id += 1
                new = old.replace('id="%s"' % src, 'id="%s"' % nid, 1)
                new = new.replace('textColor="%s"' % color, 'textColor="%s"' % BLACK, 1)
                new = new.replace('<hh:italic/>', '', 1)
                clones[src] = nid
                new_cpr.append(new)
            tag = tag.replace('charPrIDRef="%s"' % src, 'charPrIDRef="%s"' % clones[src], 1)
            entry['new_charPr'] = clones[src]
        else:
            entry['new_charPr'] = None

        s = s[:rs] + tag + body + s[re_:]
        if 'text' in f:
            ps = s.rfind('<hp:p ', 0, rs)
            pe = s.find('</hp:p>', rs)
            para = re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>', '', s[ps:pe], count=1, flags=re.S)
            s = s[:ps] + para + s[pe:]
        xml[n] = s
        report.append(entry)

    if new_cpr:
        m = re.search(r'<hh:charProperties itemCnt="(\d+)">', head)
        head = head.replace(m.group(0), '<hh:charProperties itemCnt="%d">' % (int(m.group(1)) + len(new_cpr)), 1)
        end = head.index('</hh:charProperties>')
        head = head[:end] + ''.join(new_cpr) + head[end:]
    data['Contents/header.xml'] = head.encode('utf-8')
    for n in secs:
        data[n] = xml[n].encode('utf-8')
    for n in ['Contents/header.xml'] + secs:
        ET.fromstring(data[n])  # well-formed check

    with zipfile.ZipFile(out_path, 'w') as o:
        for i in z.infolist():
            o.writestr(i, data[i.filename], compress_type=i.compress_type)
    return report


if __name__ == '__main__':
    fills = json.load(open(sys.argv[2], encoding='utf-8'))['fills']
    for e in recolor(sys.argv[1], fills, sys.argv[3]):
        print(json.dumps(e, ensure_ascii=False))
