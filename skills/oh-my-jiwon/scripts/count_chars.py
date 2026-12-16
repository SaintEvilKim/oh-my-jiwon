"""칸별 문안 글자 수 세기. 모델을 부르지 않는다. 표준 라이브러리만 쓴다.

사용:
  python count_chars.py 칸별문안.md          칸마다 글자 수를 세고 「현재 글자 수」 표기와 맞춰 본다
  python count_chars.py --plain 글.txt        파일 전체를 한 덩어리로 센다
종료코드: 0 일치(또는 --plain), 1 표기와 다른 칸이 있거나 칸을 찾지 못함, 2 파일을 읽을 수 없음.

세는 법(공백 포함, 줄바꿈 제외):
- 범위는 각 칸의 「**문안**」 줄 다음부터 「---」 줄 앞까지.
- 줄마다 줄바꿈을 떼고 이어 붙인 뒤 앞뒤 공백을 지우고 글자 수를 센다.
- 빈 줄은 0자. 글머리 기호(◦, -)와 그 뒤 공백도 센다.
"""
import re
import sys

FIELD_RE = re.compile(r"^## \[칸 (\d+)\] (.*)$")
DECLARED_RE = re.compile(r"^- 현재 글자 수: ([\d,]+)자\s*$")


def count(lines):
    """줄 목록의 글자 수. 줄바꿈 제외, 공백 포함, 앞뒤 공백 제거."""
    return len("".join(line.rstrip("\r\n") for line in lines).strip())


def parse_fields(text):
    """칸 목록: dict(no, title, declared, body_lines). declared는 표기가 없으면 None."""
    fields = []
    cur = None
    in_body = False
    for line in text.splitlines():
        m = FIELD_RE.match(line)
        if m:
            cur = {"no": int(m.group(1)), "title": m.group(2).strip(), "declared": None, "body_lines": []}
            fields.append(cur)
            in_body = False
            continue
        if cur is None:
            continue
        if in_body:
            if line.strip() == "---":
                in_body = False
                cur = None
            else:
                cur["body_lines"].append(line)
            continue
        d = DECLARED_RE.match(line)
        if d:
            cur["declared"] = int(d.group(1).replace(",", ""))
        elif line.strip() == "**문안**":
            in_body = True
    return fields


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")  # 윈도 cp949 콘솔에서 한글·기호가 깨지지 않게
    args = argv[1:]
    plain = "--plain" in args
    args = [a for a in args if a != "--plain"]
    if len(args) != 1:
        print("사용: python count_chars.py [--plain] 파일")
        return 2
    try:
        with open(args[0], encoding="utf-8-sig") as f:
            text = f.read()
    except OSError as e:
        print(f"파일을 열지 못했습니다. 파일 이름과 위치를 확인하십시오: {e}")
        return 2
    if plain:
        print(f"글자 수: {count(text.splitlines())}자 (공백 포함, 줄바꿈 제외)")
        return 0
    fields = parse_fields(text)
    if not fields:
        print("「## [칸 번호] 칸 제목」 형식의 칸을 찾지 못했습니다. 글 전체를 세려면 --plain을 붙입니다.")
        return 1
    bad = 0
    for f in fields:
        n = count(f["body_lines"])
        if f["declared"] is None:
            mark = "표기 없음"
            bad += 1
        elif f["declared"] == n:
            mark = "일치"
        else:
            mark = f"표기 {f['declared']}자와 다름"
            bad += 1
        print(f"[칸 {f['no']}] {f['title']}: {n}자 ({mark})")
    print(f"칸 {len(fields)}개, 표기와 다른 칸 {bad}개")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
