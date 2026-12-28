import tempfile
import unittest
from pathlib import Path
from audit_education import anchors, audit_repo, local_check, refs, REPOS


class AuditTest(unittest.TestCase):
    def test_refs_and_anchors(self):
        self.assertEqual(anchors("# Olá mundo\n# Olá mundo"), {"olá-mundo", "olá-mundo-1"})
        self.assertEqual(refs("![Foto](img.png) [Guia](guide.md)"), ["guide.md", "img.png"])
        self.assertEqual(len(REPOS), 13)

    def test_local_links_and_syntax(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            readme = root / "README.md"
            readme.write_text("# Tópico\n[ok](#tópico) [x](missing.md)\n![img](img.png)", encoding="utf-8")
            (root / "valid.py").write_text("print(1)", encoding="utf-8")
            (root / "invalid.py").write_text("def", encoding="utf-8")
            row = audit_repo(root)
            self.assertEqual(row["python_parsed"], 1)
            self.assertEqual(len(row["python_errors"]), 1)
            self.assertEqual(local_check(root, readme, "../outside"), "outside")
            self.assertEqual(local_check(root, readme, "#missing"), "anchor_review")
            self.assertEqual({r["status"] for r in row["links"]}, {"ok", "missing"})
