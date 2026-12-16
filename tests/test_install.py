"""설치 마법사 시험. HOME·USERPROFILE을 저장소 tmp/home_test/ 아래 새 폴더로 돌려서만 돈다.

실행: python -m unittest discover -s tests -v   (저장소 맨 위 폴더에서)
실제 ~/.claude에는 쓰지 않는다. 설치 위치가 시험 폴더 안이 아니면 시험을 멈춘다.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME_TEST = ROOT / "tmp" / "home_test"


class Install(unittest.TestCase):
    def setUp(self):
        HOME_TEST.mkdir(parents=True, exist_ok=True)
        self.home = Path(tempfile.mkdtemp(dir=HOME_TEST))
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        target = self.run_install(["--print-target"]).stdout.strip()
        self.target = Path(target)
        # 격리 확인: 설치 위치가 시험 HOME 안이 아니면 여기서 멈춘다.
        if self.home.resolve() not in self.target.resolve().parents:
            raise SystemExit("설치 위치가 시험 폴더 밖입니다: %s" % target)

    def run_install(self, args, answers=""):
        return subprocess.run([sys.executable, "-B", str(ROOT / "install.py"), *args], input=answers,
                              capture_output=True, encoding="utf-8", env=self.env, cwd=str(self.home))

    def test_install_without_hwpx(self):
        p = self.run_install([], "예\n아니오\n")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue((self.target / "SKILL.md").is_file())
        self.assertTrue((self.target / "references" / "04_경고문.md").is_file())
        self.assertFalse((self.target / "hwpx").exists())
        self.assertEqual(list(self.target.rglob("__pycache__")), [])
        receipt = json.loads((self.target / "설치영수증.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["target"], str(self.target))
        self.assertFalse(receipt["options"]["hwpx"])
        self.assertEqual(len(receipt["proof"]), 4)
        self.assertTrue(all(r["ok"] for r in receipt["proof"]), receipt["proof"])
        # 영수증의 해시가 저장소 원본과 같다.
        src = ROOT / "skills" / "fundsetup-wizard"
        for rel, digest in receipt["files"].items():
            self.assertEqual(hashlib.sha256((src / rel).read_bytes()).hexdigest(), digest, rel)

    def test_install_with_hwpx(self):
        p = self.run_install([], "예\n예\n")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue((self.target / "hwpx" / "export_hwpx.py").is_file())
        receipt = json.loads((self.target / "설치영수증.json").read_text(encoding="utf-8"))
        self.assertTrue(receipt["options"]["hwpx"])

    def test_decline_writes_nothing(self):
        p = self.run_install([], "아니오\n")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("설치하지 않았습니다", p.stdout)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_existing_folder_kept_when_declined(self):
        self.target.mkdir(parents=True)
        (self.target / "내파일.txt").write_text("그대로", encoding="utf-8")
        p = self.run_install([], "예\n아니오\n")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertEqual((self.target / "내파일.txt").read_text(encoding="utf-8"), "그대로")


if __name__ == "__main__":
    unittest.main()
