"""사실 장부(내사업장부.md) 형식 검사. 모델을 부르지 않는다. 표준 라이브러리만 쓴다.

사용: python ledger_check.py 내사업장부.md
종료코드: 0 통과, 1 형식 오류, 2 파일을 읽을 수 없음.

검사 내용(references/02_사실장부_양식.md 기준):
- 머리행이 「| 항목 | 값 | 출처·증빙 | 확인 상태 |」인 표가 있다.
- 행마다 칸이 네 개(항목 + 세 칸)다.
- 항목 이름이 정해진 24개 중 하나이고, 24개가 빠짐없이 한 번씩 있다.
- 출처·증빙 칸이 비어 있지 않다(없으면 「없음」).
- 확인 상태가 `확인`·`추정`·`모름` 셋 중 하나다.
"""
import sys

HEADER = ["항목", "값", "출처·증빙", "확인 상태"]
ITEMS = [
    "아이템요약", "기업명", "대표직업", "고객", "고객문제", "현재대안",
    "해결방법", "가격", "산출물", "생산장소", "시범실적", "고객반응",
    "경쟁", "차별점", "수익모델", "진입전략", "확장계획", "투자계획",
    "대표역량", "팀원", "협력처", "사업비계획", "일정", "사회적가치",
]
STATUSES = ["확인", "추정", "모름"]


def split_row(line):
    """마크다운 표 한 줄을 칸 목록으로 나눈다. 앞뒤 공백과 역따옴표를 뗀다."""
    cells = line.strip()[1:-1].split("|")
    return [c.strip().strip("`").strip() for c in cells]


def read_ledger(text):
    """장부 표의 행을 (줄번호, 칸 목록)으로 돌려준다. 장부 표가 없으면 None."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith("|") and split_row(line) == HEADER:
            rows = []
            for j in range(i + 2, len(lines)):  # 머리행과 구분행(|---|) 다음부터
                if not lines[j].strip().startswith("|"):
                    break
                rows.append((j + 1, split_row(lines[j])))
            return rows
    return None


def check(text):
    """오류 문장 목록을 돌려준다. 빈 목록이면 통과."""
    rows = read_ledger(text)
    if rows is None:
        return ["장부 표를 찾지 못했습니다. 표 첫 줄(머리행)이 다음과 같아야 합니다: | " + " | ".join(HEADER) + " |"]
    errors = []
    seen = []
    for lineno, cells in rows:
        if len(cells) != 4:
            errors.append(f"{lineno}번째 줄: 칸이 {len(cells)}개입니다. 항목, 값, 출처·증빙, 확인 상태 네 칸이어야 합니다.")
            continue
        item, _value, source, status = cells
        if item not in ITEMS:
            errors.append(f"{lineno}번째 줄: 정해진 항목 이름이 아닙니다: {item}")
        elif item in seen:
            errors.append(f"{lineno}번째 줄: 항목이 두 번 나옵니다: {item}")
        seen.append(item)
        if not source:
            errors.append(f"{lineno}번째 줄: 출처·증빙 칸이 비었습니다. 증빙이 없으면 「본인 답변」이나 「없음」이라고 씁니다.")
        if status not in STATUSES:
            errors.append(f"{lineno}번째 줄: 확인 상태 「{status}」는 쓸 수 없습니다. 확인, 추정, 모름 중 하나만 씁니다.")
    for item in ITEMS:
        if item not in seen:
            errors.append(f"항목이 빠졌습니다: {item}")
    return errors


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")  # 윈도 cp949 콘솔에서 한글·기호가 깨지지 않게
    if len(argv) != 2:
        print("사용: python ledger_check.py 내사업장부.md")
        return 2
    try:
        with open(argv[1], encoding="utf-8-sig") as f:
            text = f.read()
    except OSError as e:
        print(f"파일을 열지 못했습니다. 파일 이름과 위치를 확인하십시오: {e}")
        return 2
    errors = check(text)
    if errors:
        print(f"장부 검사 실패: 고칠 곳 {len(errors)}건")
        for e in errors:
            print("- " + e)
        return 1
    rows = read_ledger(text)
    counts = {s: sum(1 for _, c in rows if c[3] == s) for s in STATUSES}
    print(f"장부 검사 통과: 항목 {len(rows)}개, 확인 {counts['확인']}, 추정 {counts['추정']}, 모름 {counts['모름']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
