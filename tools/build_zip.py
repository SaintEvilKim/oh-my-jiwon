"""claude.ai 스킬 업로드용 zip을 만든다. 업로드는 하지 않는다. 표준 라이브러리만 쓴다.

사용: python tools/build_zip.py   (저장소 맨 위 폴더에서) -> dist/fundsetup-wizard.zip
- 담는 것: skills/fundsetup-wizard/ 아래 SKILL.md, references/, scripts/ (문안·장부·검수 범위)
- 빼는 것: hwpx/(로컬 전용, Node.js와 한글 파일 처리), __pycache__, *.pyc, 설치영수증.json
- examples/는 넣지 않는다(가상 예시 사업의 사실이 사용자 문안에 섞이지 않게).
- 같은 내용이면 같은 zip이 나오게 날짜를 고정하고 이름 순으로 담는다.
"""
import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "fundsetup-wizard"
SRC = ROOT / "skills" / NAME
OUT = ROOT / "dist" / (NAME + ".zip")
EXCLUDE_DIRS = {"hwpx", "__pycache__"}
EXCLUDE_FILES = {"설치영수증.json"}


def members():
    for p in sorted(SRC.rglob("*")):
        rel = p.relative_to(SRC)
        if p.is_file() and not (set(rel.parts) & EXCLUDE_DIRS) and p.name not in EXCLUDE_FILES \
                and p.suffix != ".pyc":
            yield p, (Path(NAME) / rel).as_posix()


def build():
    OUT.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for p, arc in members():
            info = zipfile.ZipInfo(arc, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, p.read_bytes())
    return OUT


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = build()
    names = zipfile.ZipFile(out).namelist()
    for n in names:
        print(n)
    print("파일 %d개, %d바이트, sha256 %s" % (len(names), out.stat().st_size,
                                              hashlib.sha256(out.read_bytes()).hexdigest()))
