"""검정 후처리 결과 판정 C1~C7. 모델을 부르지 않는다. 표준 라이브러리만 쓴다.

사용: python -X utf8 -I judge_black.py <양식.hwpx> <base.hwpx> <plan.json> <결과.hwpx> [...]
  양식     : 사용자가 공고에서 받은 원래 양식(손대지 않은 것)
  base     : kordoc patch 결과(blacken.py에 넣은 파일). 대조군으로 이 파일 자체를 결과 자리에 넣으면 실패해야 한다.
  plan.json: export_hwpx.py 계획 파일. "fills" 목록만 쓴다(find, 선택 text).
종료코드: 결과 파일 모두가 C1~C7을 통과하면 0, 아니면 1.

DEV-FUNDSETUP-1216C judge_black.py를 양식 고정값(values.py) 없이 쓰도록 바꾼 판이다.
- 채운 값: fills 항목마다 text가 있으면 text, 없으면 find.
- C1: 표 수와 모양(행·열·셀 수 순서)이 base와 같다(검정 후처리가 표를 건드리지 않음).
- C2: 채운 값마다 그 값을 가진 런이 정확히 1개.
- C3: 채운 값 런에 파란 글자 0건.
- C4: 채운 값 런의 글꼴·크기가 base에서 같은 자리(find가 든 런)의 글꼴·크기와 같다.
- C5: 양식에 없는 것이 없다(zip 항목, XML 태그, 글꼴·크기 조합, 기존 글자모양 변경).
      새 글자모양은 기존 것을 검정으로 복제한 것만 허용(기울임 제거는 C7에서 따로 본다).
- C6: 채우지 않은 런(글자모양, 글)이 base와 같다.
- C7: 채운 값 런의 글자모양에 기울임 0건.
참고 정보: 남은 파란 런 수(양식 전체), 표 수.
"""
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import analyze, is_blue, HP  # noqa: E402


def fill_values(fills):
    return [(f['find'], f.get('text', f['find'])) for f in fills]


def table_shapes(path):
    z = zipfile.ZipFile(path)
    out = []
    for n in sorted(n for n in z.namelist() if re.fullmatch(r'Contents/section\d+\.xml', n)):
        for t in ET.fromstring(z.read(n)).iter(HP + 'tbl'):
            out.append((int(t.get('rowCnt')), int(t.get('colCnt')), len(list(t.iter(HP + 'tc')))))
    return out


def tags(path):
    z = zipfile.ZipFile(path)
    s = set()
    for n in z.namelist():
        if n.endswith('.xml'):
            s |= {e.tag for e in ET.fromstring(z.read(n)).iter()}
    return s


def charprs(path):
    h = zipfile.ZipFile(path).read('Contents/header.xml').decode('utf-8')
    return {m.group(1): m.group(0) for m in re.finditer(r'<hh:charPr id="(\d+)".*?</hh:charPr>', h, re.S)}


def judge(orig, base, fills, path):
    o, b, f = analyze(orig), analyze(base), analyze(path)
    pairs = fill_values(fills)
    r, ok = {'file': path}, {}
    # C1
    got, exp = table_shapes(path), table_shapes(base)
    r['C1_tables'] = '%d (base %d, 양식 %d), shapes_equal_base=%s' % (len(got), len(exp), o['tables_all'], got == exp)
    ok['C1'] = got == exp
    # C2, C3, C4
    present, blue, font = {}, [], {}
    for find, v in pairs:
        hit = [i for i, t in f['_runs'] if v in t]
        present[v] = len(hit)
        src = [i for i, t in b['_runs'] if find in t]
        for i in hit:
            c = f['_cpr'][i]
            if is_blue(c['color']):
                blue.append('%s:%s' % (v, c['color']))
            if len(src) == 1:
                bc = b['_cpr'][src[0]]
                font[v] = '%s/%s vs base %s/%s' % (c['font'], c['h'], bc['font'], bc['h'])
                if (c['font'], c['h']) != (bc['font'], bc['h']):
                    font[v] += ' MISMATCH'
            else:
                font[v] = 'base에서 find 런 %d개 MISMATCH' % len(src)
    r['C2_present'] = present
    ok['C2'] = all(n == 1 for n in present.values())
    r['C3_blue_filled_runs'] = blue
    ok['C3'] = not blue
    r['C4_font_size'] = font
    ok['C4'] = len(font) == len(pairs) and not any('MISMATCH' in x for x in font.values())
    # C5
    oc, fc = charprs(orig), charprs(path)
    extra = {k: v for k, v in fc.items() if k not in oc}
    norm = lambda w: re.sub(r'<hh:italic/>', '', re.sub(r'textColor="[^"]*"', '', re.sub(r'id="\d+"', '', w, count=1), count=1))
    bad_extra = [k for k, v in extra.items()
                 if not any(norm(v) == norm(w) for w in oc.values()) or 'textColor="#000000"' not in v]
    changed = [k for k in oc if fc.get(k) != oc[k]]
    zip_diff = sorted(set(f['files']) ^ set(o['files']))
    new_tags = sorted(t.split('}')[-1] for t in tags(path) - tags(orig))
    new_fh = sorted(set(f['font_height_chars']) - set(o['font_height_chars']))
    r['C5_new'] = {'zip_diff': zip_diff, 'new_tags': new_tags, 'new_font_height': new_fh,
                   'extra_charPr': sorted(extra), 'bad_extra_charPr': bad_extra, 'changed_orig_charPr': changed}
    ok['C5'] = not (zip_diff or new_tags or new_fh or bad_extra or changed)
    # C6
    marks = [s for p in pairs for s in p]
    keep = lambda runs: [(i, t) for i, t in runs if not any(s in t for s in marks)]
    r['C6_unfilled_runs_equal_base'] = keep(b['_runs']) == keep(f['_runs'])
    ok['C6'] = r['C6_unfilled_runs_equal_base']
    # C7
    r['C7_italic_filled_runs'] = ['%s:charPr%s' % (v, i) for _, v in pairs
                                  for i, t in f['_runs'] if v in t and '<hh:italic' in fc[i]]
    ok['C7'] = not r['C7_italic_filled_runs']
    r['info'] = {'blue_runs_total': '%d (양식 %d)' % (f['blue_runs'], o['blue_runs']), 'chars': f['chars']}
    r['ok'] = ok
    r['PASS'] = all(ok.values())
    return r


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) < 5:
        print(__doc__)
        sys.exit(2)
    fills = json.load(open(sys.argv[3], encoding='utf-8'))['fills']
    allpass = True
    for p in sys.argv[4:]:
        res = judge(sys.argv[1], sys.argv[2], fills, p)
        allpass &= res['PASS']
        print(json.dumps(res, ensure_ascii=False))
    sys.exit(0 if allpass else 1)
