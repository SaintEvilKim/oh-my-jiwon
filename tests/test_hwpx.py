"""HWPX 내보내기 시험(선택). 양식 파일은 저장소에 없으므로 환경변수로 줄 때만 돈다.

실행: FUNDSETUP_TEST_FORM=<예비창업패키지 사업계획서 양식.hwpx> python -m unittest tests.test_hwpx -v
- Node.js(npx)와 인터넷(처음 kordoc 내려받기)이 필요하다. 결과는 저장소 tmp/hwpx_test/ 아래에 둔다.
- 계획 파일 tests/fixtures/hwpx_plan_가상반찬.json은 그 양식의 안내 글에 맞춘 것이다.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HWPX = ROOT / "skills" / "fundsetup-wizard" / "hwpx"
PLAN = ROOT / "tests" / "fixtures" / "hwpx_plan_가상반찬.json"
FORM = os.environ.get("FUNDSETUP_TEST_FORM")


@unittest.skipUnless(FORM and Path(FORM).is_file() and shutil.which("npx"), "FUNDSETUP_TEST_FORM 또는 npx 없음")
class ExportHwpx(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = ROOT / "tmp" / "hwpx_test"
        base.mkdir(parents=True, exist_ok=True)
        cls.out = Path(tempfile.mkdtemp(dir=base))
        cls.p = subprocess.run([sys.executable, "-X", "utf8", "-I", "-B", str(HWPX / "export_hwpx.py"), "build",
                                FORM, str(PLAN), str(cls.out)], capture_output=True, encoding="utf-8")

    def judge(self, target):
        p = subprocess.run([sys.executable, "-X", "utf8", "-I", "-B", str(HWPX / "judge_black.py"), FORM,
                            str(self.out / "patched.hwpx"), str(PLAN), str(target)],
                           capture_output=True, encoding="utf-8")
        return p.returncode, json.loads(p.stdout.splitlines()[0])

    def test_build_passes_c1_to_c7(self):
        self.assertEqual(self.p.returncode, 0, self.p.stdout + self.p.stderr)
        code, r = self.judge(self.out / "export.hwpx")
        self.assertEqual(code, 0)
        self.assertEqual(sorted(r["ok"]), ["C1", "C2", "C3", "C4", "C5", "C6", "C7"])
        self.assertTrue(all(r["ok"].values()), r["ok"])

    def test_control_fails_on_blue_and_italic(self):
        # 검정 후처리 전 파일(kordoc 반영본)은 파란 글자(C3)와 기울임(C7)에서 떨어져야 한다.
        code, r = self.judge(self.out / "patched.hwpx")
        self.assertEqual(code, 1)
        self.assertFalse(r["ok"]["C3"])
        self.assertFalse(r["ok"]["C7"])
        self.assertTrue(r["C3_blue_filled_runs"])


if __name__ == "__main__":
    unittest.main()
