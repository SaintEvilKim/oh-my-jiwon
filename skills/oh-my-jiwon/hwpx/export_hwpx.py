"""로컬 전용 HWPX 내보내기(사람 확인 필수). 모델을 부르지 않는다.

사용:
  python -X utf8 -I export_hwpx.py extract <양식.hwpx> <편집용.md>
  python -X utf8 -I export_hwpx.py build <양식.hwpx> <plan.json> <결과폴더>

extract: kordoc로 양식을 서식 보존 편집용 Markdown(--keep-layout-tables)으로 뽑는다.
build  : 1) extract  2) plan의 "replace"를 편집용 Markdown에 적용  3) kordoc patch로 양식에 반영
         4) blacken.py로 채운 글자를 검정·기울임 없음으로(글꼴·크기 유지)  5) judge_black.py C1~C7
         결과폴더에 export.hwpx와 중간 파일(edit_orig.md, edit_filled.md, patched.hwpx,
         blacken.json, judge.json)을 둔다. 양식 파일은 읽기만 한다.

plan.json:
  {"replace": [{"old": "편집용 Markdown 속 글", "new": "바꿀 글"},
               {"after": "이 글 뒤에서", "old": "처음 나오는 이 글을", "new": "바꾼다"}],
   "fills":   [{"find": "채운 값"}, {"find": "양식에 남은 글", "text": "덮어쓸 값"}]}
  - "after"가 없으면 "old"는 편집용 Markdown에 정확히 한 번 있어야 한다. "after"도 정확히 한 번.
  - "fills"는 blacken.py 형식 그대로다. 채운 값은 한 줄 값만 된다(줄바꿈은 버려짐).

kordoc: 기본은 `npx -y kordoc@4.25.92`. 환경변수 OHMYJIWON_KORDOC에 명령 앞부분을 공백으로 나눠
넣으면 그 명령을 쓴다. KORDOC_NO_HANCOM=1을 늘 붙여 kordoc가 한글 프로그램을 부르지 않게 한다.
종료코드: 0 C1~C7 통과, 1 판정 실패 또는 계획 오류, 2 kordoc 실행 실패.
"""
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blacken import recolor  # noqa: E402
from judge_black import judge  # noqa: E402

KORDOC_VERSION = '4.25.92'


def kordoc_cmd():
    env_cmd = os.environ.get('OHMYJIWON_KORDOC')
    if env_cmd:
        return env_cmd.split()
    npx = shutil.which('npx')
    if not npx:
        raise SystemExit('npx를 찾지 못했습니다. HWPX 내보내기를 쓰려면 Node.js를 설치하십시오. 설치가 어려우면 칸별 문안을 양식에 직접 붙여 넣어도 됩니다.')
    return [npx, '-y', 'kordoc@' + KORDOC_VERSION]


def run_kordoc(args, log):
    env = dict(os.environ, KORDOC_NO_HANCOM='1')
    p = subprocess.run(kordoc_cmd() + args, capture_output=True, encoding='utf-8', errors='replace', env=env)
    log.append({'args': args, 'rc': p.returncode, 'stdout': p.stdout[-2000:], 'stderr': p.stderr[-2000:]})
    return p.returncode


def extract(form, md_out, log):
    rc = run_kordoc([form, '--keep-layout-tables', '-o', md_out], log)
    if rc != 0 or not os.path.exists(md_out):
        raise SystemExit(2)


def apply_replace(text, steps):
    for k, st in enumerate(steps):
        old, new = st['old'], st['new']
        if 'after' in st:
            if text.count(st['after']) != 1:
                raise ValueError('replace %d: after가 %d번 나옵니다: %r' % (k, text.count(st['after']), st['after']))
            j = text.find(old, text.index(st['after']))
            if j < 0:
                raise ValueError('replace %d: after 뒤에 old가 없습니다: %r' % (k, old))
        else:
            if text.count(old) != 1:
                raise ValueError('replace %d: old가 %d번 나옵니다: %r' % (k, text.count(old), old))
            j = text.index(old)
        text = text[:j] + new + text[j + len(old):]
    return text


def build(form, plan_path, out_dir):
    plan = json.load(open(plan_path, encoding='utf-8'))
    os.makedirs(out_dir, exist_ok=True)
    p = lambda name: os.path.join(out_dir, name)
    log = []
    try:
        extract(form, p('edit_orig.md'), log)
        src = open(p('edit_orig.md'), encoding='utf-8', newline='').read()
        try:
            filled = apply_replace(src, plan.get('replace', []))
        except ValueError as e:
            print('plan.json 오류:', e)
            return 1
        open(p('edit_filled.md'), 'w', encoding='utf-8', newline='').write(filled)
        rc = run_kordoc(['patch', form, p('edit_filled.md'), '-o', p('patched.hwpx')], log)
        if rc not in (0, 2) or not os.path.exists(p('patched.hwpx')):
            print('HWPX 파일을 만들지 못했습니다(kordoc patch 종료코드 %d). 자세한 기록: kordoc_log.json' % rc)
            return 2
        if rc == 2:
            print('알림: 일부 칸이 양식에 제대로 들어가지 않았을 수 있습니다(kordoc 종료코드 2). 아래 판정 결과를 먼저 보십시오. 자세한 기록은 kordoc_log.json에 있습니다.')
    finally:
        json.dump(log, open(p('kordoc_log.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    report = recolor(p('patched.hwpx'), plan['fills'], p('export.hwpx'))
    json.dump(report, open(p('blacken.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    res = judge(form, p('patched.hwpx'), plan['fills'], p('export.hwpx'))
    json.dump(res, open(p('judge.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('결과 파일:', p('export.hwpx'))
    print('판정(C1~C7):', ' '.join('%s %s' % (k, '통과' if v else '실패') for k, v in res['ok'].items()))
    print('양식에 남은 파란 글자 구간 수:', res['info']['blue_runs_total'])
    print('사람 확인 필요: 한글 프로그램에서 결과 파일을 열어 쪽수, 표 모양, 채운 칸을 직접 확인하십시오. 양식에 남은 파란 안내 문구는 지운 뒤 제출하십시오.')
    return 0 if res['PASS'] else 1


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    if len(argv) == 4 and argv[1] == 'extract':
        log = []
        try:
            extract(argv[2], argv[3], log)
        finally:
            if log and log[-1]['rc'] != 0:
                print(log[-1]['stderr'])
        print('편집용 Markdown:', argv[3])
        return 0
    if len(argv) == 5 and argv[1] == 'build':
        return build(argv[2], argv[3], argv[4])
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
