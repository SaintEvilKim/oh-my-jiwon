"""장부 밖 수치 검출. 모델을 부르지 않는다. 표준 라이브러리만 쓴다.

사용: python number_check.py 내사업장부.md 문안.md
종료코드: 0 장부 밖 수치 0건, 1 장부 밖 수치 있음(또는 장부 표 없음), 2 파일을 읽을 수 없음.

방법:
- 숫자는 정규식 \\d[\\d,]*(?:\\.\\d+)? 로 뽑고 쉼표를 뗀 값으로 비교한다.
- 장부 쪽 숫자는 장부 표의 「값」 칸에서만 뽑는다.
- 문안 파일에 「## [칸 번호] 칸 제목」 칸이 있으면 각 칸의 「**문안**」 부분만 보고, 없으면 파일 전체를 본다.

한계: 같은 숫자가 장부 어딘가에 있으면 뜻이 달라도 통과한다(장부의 12가구를 문안에서 12개월로
써도 못 잡는다). 숫자가 없는 과장도 잡지 못한다. 숫자가 붙은 문장은 사람이 한 번 더 읽는다.
"""
import os
import re
import sys

# python -I로 돌리거나 다른 폴더에서 돌려도 같은 폴더의 도구를 찾게 한다.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from count_chars import parse_fields  # noqa: E402
from ledger_check import read_ledger  # noqa: E402

NUMBER_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")


def numbers(text):
    """글에서 숫자를 뽑아 쉼표를 뗀 문자열 목록으로 돌려준다."""
    return [m.group(0).replace(",", "") for m in NUMBER_RE.finditer(text)]


def ledger_numbers(ledger_text):
    rows = read_ledger(ledger_text)
    if rows is None:
        return None
    return {n for _, cells in rows if len(cells) == 4 for n in numbers(cells[1])}


def draft_parts(draft_text):
    """(이름, 글) 목록. 칸이 있으면 칸마다 문안 부분, 없으면 전체 한 덩어리."""
    fields = parse_fields(draft_text)
    if fields:
        return [(f"[칸 {f['no']}] {f['title']}", "\n".join(f["body_lines"])) for f in fields]
    return [("전체", draft_text)]


def find_outside(ledger_text, draft_text):
    """장부 밖 수치 목록: (이름, 숫자, 그 숫자가 든 줄)."""
    known = ledger_numbers(ledger_text)
    if known is None:
        return None
    found = []
    for name, body in draft_parts(draft_text):
        for line in body.splitlines():
            for n in numbers(line):
                if n not in known:
                    found.append((name, n, line.strip()))
    return found


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")  # 윈도 cp949 콘솔에서 한글·기호가 깨지지 않게
    if len(argv) != 3:
        print("사용: python number_check.py 내사업장부.md 문안.md")
        return 2
    try:
        with open(argv[1], encoding="utf-8-sig") as f:
            ledger_text = f.read()
        with open(argv[2], encoding="utf-8-sig") as f:
            draft_text = f.read()
    except OSError as e:
        print(f"파일을 열지 못했습니다. 파일 이름과 위치를 확인하십시오: {e}")
        return 2
    found = find_outside(ledger_text, draft_text)
    if found is None:
        print("장부 표를 찾지 못했습니다. 먼저 ledger_check.py로 장부를 검사하십시오.")
        return 1
    print(f"장부 밖 수치: {len(found)}건")
    for name, n, line in found:
        print(f"- {name} 「{n}」: {line}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
