#!/usr/bin/env python3
"""Regression tests. Run: python tests/test_scripts.py"""
import os, pathlib, subprocess, sys, tempfile, unittest, zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]

def run(script, *args, env=None, cwd=None):
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / script), *args], capture_output=True,
                       text=True, cwd=cwd, env={**os.environ, **(env or {})})
    return r.returncode, r.stdout + r.stderr

class Gate(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())

    def gate(self, name, body, *args):
        f = self.d / name
        f.write_bytes(body if isinstance(body, bytes) else body.encode())
        return run("gate.py", str(f), *args, cwd=self.d)[0]

    def test_clean(self):
        self.assertEqual(self.gate("a.txt", "سلام، کار آماده است.\nwell-known\n"), 0)

    def test_reported_misses(self):
        for body in ("سلام-دنیا", "password: Abc12345", "رمز عبور: 98765", "مبلغ: [مبلغ]"):
            self.assertEqual(self.gate("a.txt", body), 1, body)

    def test_diacritics(self):
        self.assertEqual(self.gate("a.txt", "گروه اُمووُرا", "--forbid", "اموورا"), 1)

    def test_unread_is_not_pass(self):
        self.assertEqual(self.gate("a.png", b"\x89PNG"), 2)
        self.assertNotEqual(self.gate("a.pdf", b"%PDF-1.4"), 0)

    def test_word_comment(self):
        f = self.d / "a.docx"
        with zipfile.ZipFile(f, "w") as z:
            z.writestr("word/document.xml", "<w:p><w:t>ok</w:t></w:p>")
            z.writestr("word/comments.xml", "<w:p><w:t>Counterturn note</w:t></w:p>")
        self.assertEqual(run("gate.py", str(f), "--seen", str(f))[0], 1)

class Ledger(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())
        self.env = {"COUNTERTURN_LEDGER": str(self.d / "l.jsonl")}

    def led(self, *args):
        return run("ledger.py", *args, env=self.env, cwd=self.d)

    def fix(self, text):
        return ("--cause", "c", "--fix", text, "--surfaces", "s")

    def test_missing_and_corrupt(self):
        self.assertIn("MISSING", self.led("brief")[1])
        (self.d / "l.jsonl").write_text("{broken")
        code, out = self.led("brief")
        self.assertIn("CORRUPT", out)
        self.assertNotIn("Traceback", out)

    def test_history_and_strategy(self):
        self.led("init")
        self.led("add", "--phenomenon", "p", *self.fix("f1"))
        self.led("verify", "1", "--proof", "first proof")
        for i in (2, 3):
            self.led("regress", "1", "--proof", "again")
            self.assertEqual(self.led("refix", "1", *self.fix(f"f{i}"))[0], 0)
        self.led("regress", "1", "--proof", "again")
        self.assertIn("Change strategy", self.led("refix", "1", *self.fix("f4"))[1])
        self.assertIn("first proof", self.led("show", "1")[1])

if __name__ == "__main__":
    unittest.main()
