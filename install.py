"""설치 마법사. 스킬 폴더를 Claude Code 개인 스킬 폴더(~/.claude/skills/)로 복사한다.

사용: python install.py              (저장소 맨 위 폴더에서, 질문에 답하며 설치)
      python install.py --print-target   (설치할 위치만 출력하고 끝)

순서: 1) 컴퓨터 환경 확인  2) 설치 질문  3) 항목별 동의 후 복사  4) 설치 영수증 만들기  5) 설치한 도구 동작 확인
- 표준 라이브러리만 쓴다. 인터넷에 접속하지 않는다. 설치 위치 밖에는 쓰지 않는다.
- 동의하지 않으면 아무것도 쓰지 않고 끝난다(종료코드 1).
종료코드: 0 설치와 동작 증명 통과, 1 취소 또는 동작 증명 실패, 2 환경 문제.
"""
import datetime
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL_NAME = "fundsetup-wizard"
SOURCE = ROOT / "skills" / SKILL_NAME
RECEIPT = "설치영수증.json"


def target_dir():
    return Path.home() / ".claude" / "skills" / SKILL_NAME


def ask(question, default=False):
    """예/아니오 질문. 빈 답은 기본값."""
    hint = "[예/아니오, Enter만 누르면 %s]" % ("예" if default else "아니오")
    try:
        answer = input("%s %s: " % (question, hint)).strip().lower()
    except EOFError:
        answer = ""
    if not answer:
        return default
    return answer in {"예", "네", "y", "yes", "ㅇ"}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_env():
    """환경 확인. (문제 목록, 정보) 를 돌려준다."""
    problems = []
    if sys.version_info < (3, 8):
        problems.append("파이썬 3.8 이상이 필요합니다. 지금 버전은 %s입니다." % platform.python_version())
    if not (SOURCE / "SKILL.md").is_file():
        problems.append("스킬 폴더를 찾지 못했습니다. 저장소를 통째로 내려받았는지 확인하십시오: %s" % SOURCE)
    info = {
        "python": platform.python_version(),
        "os": platform.platform(),
        "claude_cli": bool(shutil.which("claude")),
        "npx": bool(shutil.which("npx")),
    }
    return problems, info


def ignore(include_hwpx):
    def _ignore(folder, names):
        skip = {n for n in names if n == "__pycache__" or n.endswith(".pyc")}
        if not include_hwpx and Path(folder) == SOURCE:
            skip |= {"hwpx"}
        return skip
    return _ignore


def prove(target):
    """설치된 도구로 계약 검사 일부를 돌린다(저장소의 예시 파일 사용)."""
    scripts = target / "scripts"
    ex = ROOT / "examples"
    checks = [
        ("ledger_check.py", [ex / "05_샘플_장부.md"], 0, "항목 24개"),
        ("count_chars.py", [ex / "06_샘플_칸별문안.md"], 0, "표기와 다른 칸 0개"),
        ("number_check.py", [ex / "05_샘플_장부.md", ex / "06_샘플_칸별문안.md"], 0, "장부 밖 수치: 0건"),
        ("number_check.py", [ex / "05_샘플_장부.md", ROOT / "tests" / "fixtures" / "검수용초안.md"], 1, "장부 밖 수치: 1건"),
    ]
    results = []
    for script, args, code, phrase in checks:
        p = subprocess.run([sys.executable, "-I", "-B", str(scripts / script), *map(str, args)],
                           capture_output=True, encoding="utf-8", cwd=str(target))
        ok = p.returncode == code and phrase in p.stdout
        results.append({"tool": script, "files": [a.name for a in args], "rc": p.returncode,
                        "expected_rc": code, "expected": phrase, "ok": ok})
    return results


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    target = target_dir()
    if "--print-target" in argv:
        print(target)
        return 0

    print("1) 컴퓨터 환경 확인")
    problems, info = check_env()
    print("   파이썬 %s, Claude Code 명령 %s, Node.js(npx, HWPX 내보내기에만 필요) %s" % (
        info["python"], "있음" if info["claude_cli"] else "못 찾음", "있음" if info["npx"] else "못 찾음"))
    if problems:
        for p in problems:
            print("   설치할 수 없습니다: " + p)
        return 2

    print("2) 설치 질문")
    print("   설치 위치: %s" % target)
    if not ask("위 설치 위치에 스킬을 설치할까요?"):
        print("설치하지 않았습니다. 아무 파일도 바꾸지 않았습니다.")
        return 1
    if target.exists() and not ask("같은 이름의 폴더가 이미 있습니다. 안의 파일을 모두 지우고 새로 설치할까요?"):
        print("설치하지 않았습니다. 기존 폴더는 그대로입니다.")
        return 1
    print("   HWPX 내보내기: 한글 양식 파일(.hwpx)에 칸별 문안을 옮겨 넣은 파일을 만듭니다. 만든 파일은 한글에서 직접 열어 확인해야 합니다.")
    include_hwpx = ask("로컬 전용 HWPX 내보내기(사람 확인 필수, Node.js 필요)도 넣을까요?")

    print("3) 파일 복사")
    if target.exists():
        shutil.rmtree(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SOURCE, target, ignore=ignore(include_hwpx))
    files = sorted(p for p in target.rglob("*") if p.is_file())
    print("   파일 %d개를 복사했습니다." % len(files))

    print("4) 설치 영수증 만들기")
    receipt = {
        "skill": SKILL_NAME,
        "installed_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": str(SOURCE),
        "target": str(target),
        "options": {"hwpx": include_hwpx},
        "environment": info,
        "files": {p.relative_to(target).as_posix(): sha256(p) for p in files},
    }

    print("5) 설치한 도구 동작 확인")
    proof = prove(target)
    receipt["proof"] = proof
    (target / RECEIPT).write_text(json.dumps(receipt, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in proof:
        print("   %s %s: %s" % ("통과" if r["ok"] else "실패", r["tool"], ", ".join(r["files"])))
    print("   설치 영수증: %s" % (target / RECEIPT))
    if not all(r["ok"] for r in proof):
        print("설치한 도구 동작 확인에 실패했습니다. 스킬 폴더는 복사됐지만 도구가 제대로 돌지 않을 수 있습니다. 설치 영수증의 proof 부분에 실패한 검사가 적혀 있습니다.")
        return 1
    print("설치를 마쳤습니다. Claude Code를 다시 시작한 뒤 「지원사업 사업계획서를 준비하고 싶어요」처럼 말해 시작하십시오.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
