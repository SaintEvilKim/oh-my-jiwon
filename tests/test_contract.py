"""계약 검사. 모델을 부르지 않는다. 표준 라이브러리만 쓴다.

실행: python -m unittest discover -s tests -v   (저장소 맨 위 폴더에서)
"""
import hashlib
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "fundsetup-wizard"
REFS = SKILL / "references"
SCRIPTS = SKILL / "scripts"
EXAMPLES = ROOT / "examples"
FIXTURES = ROOT / "tests" / "fixtures"

sys.path.insert(0, str(SCRIPTS))
import count_chars  # noqa: E402
import ledger_check  # noqa: E402
import number_check  # noqa: E402

# 문서작성팀 final 01~07 원본의 SHA-256. 저장소 파일은 원본과 바이트가 같아야 한다(보호 문구).
PROTECTED = {
    REFS / "01_인터뷰_질문지.md": "18736a153919fa2f07802607fda64874331beefdd74d516d7a0cbbc224e8106e",
    REFS / "02_사실장부_양식.md": "955dd9690baf8ff6324898e38804b1e01b680904615a96f3e0b3294f6f135a56",
    REFS / "03_작성_규칙.md": "6e1e23471a8e088ee68b406812868f259750d1ee40f1dba2cfc3ee6ffc491232",
    REFS / "04_경고문.md": "edab01c242ec923d4059f86164642811a39284fb2479eb91e0b0d676ee071ea0",
    EXAMPLES / "05_샘플_장부.md": "b8041b5ad23ef99ef7693f4416ada79dbabf9fde213118970912736b0f4138e2",
    EXAMPLES / "06_샘플_칸별문안.md": "4dc2bd2f167d6e74bf215aa2ba42bc96f8ff023fac8ba794910700268ad3e442",
    EXAMPLES / "07_샘플_검수리포트.md": "c5a7b3e3adddfa8c2cdf87080f01d981e294e316e482d22c1d0ea8a7d8c00bb2",
}

# 문서작성팀 보고서에 적힌 06 칸 1~11 글자 수.
EXPECTED_COUNTS = [40, 17, 3, 8, 9, 14, 180, 364, 399, 377, 140]

# 파일마다 반드시 들어 있어야 하는 규칙 문구.
REQUIRED_PHRASES = {
    SKILL / "SKILL.md": [
        "name: fundsetup-wizard",
        "한 번에 한 질문",
        "`확인`·`추정`·`모름`",
        "[빈칸: 항목이름]",
        "references/01_인터뷰_질문지.md",
        "references/03_작성_규칙.md",
        "references/04_경고문.md",
        "그대로 보여 준다",
        "지원 가능 / 불가 / 확인 필요",
        "근거 문장이 없으면 「확인 필요」",
        "양식 글자 제한 없음",
        "최대 약점 1개",
        "장부 밖 수치",
        "scripts/ledger_check.py",
        "scripts/count_chars.py",
        "scripts/number_check.py",
        "hwpx/안내.md",
        "로컬 전용 선택 기능",
    ],
    SKILL / "hwpx" / "안내.md": ["사람이 한글에서 열어 확인", "hwpx/export_hwpx.py", "hwpx/com_check.py",
                                 "C1", "C7", "채운 칸 밖의 파란 안내 문구는 지우지 않는다"],
    REFS / "사실장부.md": ["02_사실장부_양식.md", "`확인`", "`추정`", "`모름`", "scripts/ledger_check.py"],
    REFS / "자격점검.md": ["지원 가능", "불가", "확인 필요", "그대로 인용", "근거 문장이 없으면 판정은 언제나 「확인 필요」"],
    REFS / "칸별문안.md": ["양식 글자 제한 없음", "현재 글자 수", "[빈칸: 항목이름]", "scripts/count_chars.py", "scripts/number_check.py"],
    REFS / "검수리포트.md": ["최대 약점 1개", "누구나 쓸 수 있는 문장", "다시 여쭙는 질문", "scripts/number_check.py", "검수만 받는 경로", "이 검수가 못 잡는 것"],
}


def run(script, *args):
    """에이전트가 쓰는 경로 그대로 명령줄로 도구를 돌린다."""
    p = subprocess.run(
        [sys.executable, str(SCRIPTS / script), *map(str, args)],
        capture_output=True, encoding="utf-8",
    )
    return p.returncode, p.stdout


class ProtectedText(unittest.TestCase):
    def test_protected_files_byte_identical(self):
        for path, digest in PROTECTED.items():
            with self.subTest(path=path.name):
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)

    def test_examples_keep_fictional_first_line(self):
        for name in ["05_샘플_장부.md", "06_샘플_칸별문안.md", "07_샘플_검수리포트.md"]:
            with self.subTest(name=name):
                first = (EXAMPLES / name).read_text(encoding="utf-8").splitlines()[0]
                self.assertEqual(first, "가상 예시: 실제 사업·인물과 무관")


class RulePhrases(unittest.TestCase):
    def test_required_phrases_present(self):
        for path, phrases in REQUIRED_PHRASES.items():
            text = path.read_text(encoding="utf-8")
            for phrase in phrases:
                with self.subTest(file=path.name, phrase=phrase):
                    self.assertIn(phrase, text)

    def test_status_values_in_template(self):
        self.assertEqual(ledger_check.STATUSES, ["확인", "추정", "모름"])
        template = (REFS / "02_사실장부_양식.md").read_text(encoding="utf-8")
        for item in ledger_check.ITEMS:
            with self.subTest(item=item):
                self.assertIn(f"| `{item}` |", template)

    def test_no_em_dash(self):
        for path in ROOT.rglob("*"):
            if path.suffix in {".md", ".py"} and "tmp" not in path.relative_to(ROOT).parts:
                with self.subTest(path=str(path.relative_to(ROOT))):
                    self.assertNotIn(chr(0x2014), path.read_text(encoding="utf-8"))  # 줄표


class UploadZip(unittest.TestCase):
    def test_zip_members(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import build_zip
        arcs = [arc for _, arc in build_zip.members()]
        self.assertIn("fundsetup-wizard/SKILL.md", arcs)
        for name in ["01_인터뷰_질문지.md", "02_사실장부_양식.md", "03_작성_규칙.md", "04_경고문.md"]:
            self.assertIn("fundsetup-wizard/references/" + name, arcs)
        for name in ["ledger_check.py", "count_chars.py", "number_check.py"]:
            self.assertIn("fundsetup-wizard/scripts/" + name, arcs)
        self.assertFalse([a for a in arcs if "/hwpx/" in a or a.endswith((".pyc", ".hwpx", ".hwp"))], arcs)
        self.assertFalse([a for a in arcs if "examples" in a or "설치영수증" in a], arcs)

    def test_skill_no_longer_says_no_hwpx(self):
        self.assertNotIn("이 판에는 HWP·HWPX 파일 내보내기가 없다", (SKILL / "SKILL.md").read_text(encoding="utf-8"))


class LedgerCheck(unittest.TestCase):
    def test_example_ledger_passes(self):
        code, out = run("ledger_check.py", EXAMPLES / "05_샘플_장부.md")
        self.assertEqual(code, 0, out)
        self.assertIn("항목 24개, 확인 12, 추정 9, 모름 3", out)

    def test_template_ledger_passes(self):
        # 02 양식의 「장부 파일 형식」 표(모두 `모름`)도 통과해야 한다.
        self.assertEqual(ledger_check.check((REFS / "02_사실장부_양식.md").read_text(encoding="utf-8")), [])

    def test_bad_status_rejected(self):
        code, out = run("ledger_check.py", FIXTURES / "잘못된장부_아마.md")
        self.assertEqual(code, 1, out)
        self.assertIn("확인 상태 「아마」는 쓸 수 없습니다", out)

    def test_unknown_and_missing_item_rejected(self):
        text = (EXAMPLES / "05_샘플_장부.md").read_text(encoding="utf-8").replace("| `가격` |", "| `판매가` |")
        errors = ledger_check.check(text)
        self.assertIn("정해진 항목 이름이 아닙니다: 판매가", "\n".join(errors))
        self.assertIn("항목이 빠졌습니다: 가격", "\n".join(errors))

    def test_wrong_cell_count_rejected(self):
        text = (EXAMPLES / "05_샘플_장부.md").read_text(encoding="utf-8").replace(
            "| `기업명` | 가상반찬(가칭) | 본인 답변 | `확인` |", "| `기업명` | 가상반찬(가칭) | `확인` |")
        self.assertIn("칸이 3개입니다", "\n".join(ledger_check.check(text)))


class CountChars(unittest.TestCase):
    def test_example_counts_match_writing_team(self):
        code, out = run("count_chars.py", EXAMPLES / "06_샘플_칸별문안.md")
        self.assertEqual(code, 0, out)
        self.assertIn("칸 11개, 표기와 다른 칸 0개", out)
        fields = count_chars.parse_fields((EXAMPLES / "06_샘플_칸별문안.md").read_text(encoding="utf-8"))
        self.assertEqual([count_chars.count(f["body_lines"]) for f in fields], EXPECTED_COUNTS)

    def test_wrong_declared_count_detected(self):
        text = (EXAMPLES / "06_샘플_칸별문안.md").read_text(encoding="utf-8").replace("- 현재 글자 수: 40자", "- 현재 글자 수: 41자")
        fields = count_chars.parse_fields(text)
        self.assertEqual(fields[0]["declared"], 41)
        self.assertNotEqual(count_chars.count(fields[0]["body_lines"]), fields[0]["declared"])

    def test_counting_rule(self):
        # 공백 포함, 줄바꿈 제외, 앞뒤 공백 제거, 빈 줄 0자.
        self.assertEqual(count_chars.count(["", "◦ 가 나\r\n", "\n", "- 다 \n", ""]), len("◦ 가 나- 다"))


class NumberCheck(unittest.TestCase):
    def test_example_draft_has_no_outside_numbers(self):
        code, out = run("number_check.py", EXAMPLES / "05_샘플_장부.md", EXAMPLES / "06_샘플_칸별문안.md")
        self.assertEqual(code, 0, out)
        self.assertIn("장부 밖 수치: 0건", out)

    def test_review_draft_detects_95(self):
        code, out = run("number_check.py", EXAMPLES / "05_샘플_장부.md", FIXTURES / "검수용초안.md")
        self.assertEqual(code, 1, out)
        self.assertIn("장부 밖 수치: 1건", out)
        found = number_check.find_outside(
            (EXAMPLES / "05_샘플_장부.md").read_text(encoding="utf-8"),
            (FIXTURES / "검수용초안.md").read_text(encoding="utf-8"))
        self.assertEqual([n for _, n, _ in found], ["95"])

    def test_review_draft_fixture_matches_07(self):
        # 픽스처의 초안 본문이 07 검수 리포트에 실린 초안과 같은지 본다.
        fixture = (FIXTURES / "검수용초안.md").read_text(encoding="utf-8").split("\n\n", 1)[1]
        self.assertIn(fixture, (EXAMPLES / "07_샘플_검수리포트.md").read_text(encoding="utf-8"))
        self.assertIn("**95**", (EXAMPLES / "07_샘플_검수리포트.md").read_text(encoding="utf-8"))

    def test_isolated_mode_other_folder(self):
        # python -I(스크립트 폴더가 sys.path에 없음)로, 저장소 밖 작업 폴더에서 돌려도 동작해야 한다.
        for script, args, expected in [
            ("number_check.py", [EXAMPLES / "05_샘플_장부.md", FIXTURES / "검수용초안.md"], (1, "장부 밖 수치: 1건")),
            ("number_check.py", [EXAMPLES / "05_샘플_장부.md", EXAMPLES / "06_샘플_칸별문안.md"], (0, "장부 밖 수치: 0건")),
            ("ledger_check.py", [EXAMPLES / "05_샘플_장부.md"], (0, "항목 24개")),
            ("count_chars.py", [EXAMPLES / "06_샘플_칸별문안.md"], (0, "칸 11개")),
        ]:
            with self.subTest(script=script, args=[a.name for a in args]):
                p = subprocess.run(
                    [sys.executable, "-I", str(SCRIPTS / script), *map(str, args)],
                    capture_output=True, encoding="utf-8", cwd=str(Path(sys.executable).parent),
                )
                self.assertEqual(p.returncode, expected[0], p.stdout + p.stderr)
                self.assertIn(expected[1], p.stdout)

    def test_comma_numbers(self):
        self.assertEqual(number_check.numbers("월 59,000원, 7건 중 5건, 1.5배"), ["59000", "7", "5", "1.5"])


if __name__ == "__main__":
    unittest.main()
