"""python3 -m unittest discover tools"""
import json, os, shutil, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs_check as dc


def sh(d, *a):
    subprocess.run(["git", *a], cwd=d, check=True, capture_output=True)


class DocsCheckTests(unittest.TestCase):
    def setUp(self):
        self.r = tempfile.mkdtemp(prefix="docs-check-")
        sh(self.r, "init", "-q", "-b", "main"); sh(self.r, "config", "user.email", "t@e.com"); sh(self.r, "config", "user.name", "t")
        self.w("src/cli.py", "print(1)\n")
        self.w("package.json", json.dumps({"scripts": {"dev": "x"}}))
        self.w("docs.yaml", "docs:\n  - path: README.md\n    kind: prose\n    describes: [src/]\n    max_lines: 40\n    sections: [Status]\n"
                            "  - path: docs/decisions/\n    kind: record\n")
        self.w("docs/decisions/0001-x.md", "# One\n[back](../../README.md)\n")
        self.w("README.md", "# Tool\n\n## Status\nWorks.\n\n```bash\npython3 src/cli.py\npnpm dev\n```\n\n"
                            "<!-- generated:table -->\n| a |\n<!-- /generated:table -->\n")
        text = open(os.path.join(self.r, "README.md")).read()
        self.w("README.md", dc.replace_block(text, "table", "| a |\n"))
        sh(self.r, "add", "-A"); sh(self.r, "commit", "-q", "-m", "start")

    def tearDown(self):
        shutil.rmtree(self.r, ignore_errors=True)

    def w(self, p, text):
        os.makedirs(os.path.dirname(os.path.join(self.r, p)) or self.r, exist_ok=True)
        with open(os.path.join(self.r, p), "w") as f:
            f.write(text)

    def test_clean(self):
        r = dc.check(self.r)
        self.assertEqual((r["errors"], r["warnings"]), ([], []))

    def test_errors(self):
        text = open(os.path.join(self.r, "README.md")).read()
        text = text.replace("## Status", "## Usage").replace("python3 src/cli.py", "python3 src/gone.py\npnpm -C . nope")
        text = text.replace("| a |", "| b |") + "\n![shot](docs/images/x.png)\n[d](docs/missing.md)\n" + "line\n" * 40
        self.w("README.md", text)
        shutil.rmtree(os.path.join(self.r, "src"))
        errs = "\n".join(dc.check(self.r)["errors"])
        for want in ("section 'Status'", "src/gone.py", "no script nope", "edited by hand", "docs/images/x.png", "docs/missing.md",
                     "over its limit", "describes src/"):
            self.assertIn(want, errs)

    def test_build_outputs_are_not_required(self):
        text = open(os.path.join(self.r, "README.md")).read()
        self.w("README.md", text.replace("pnpm dev", "pnpm dev\nnode packages/cli/dist/cli.js mcp\nnode build/x.js"))
        self.assertEqual(dc.check(self.r)["errors"], [])

    def test_drift_and_change_warning(self):
        self.w("src/cli.py", "print(2)\n"); sh(self.r, "commit", "-qam", "change cli")
        r = dc.check(self.r, base="HEAD~1")
        self.assertEqual(r["drift"]["README.md"]["commits"], 1)
        self.assertEqual(len(r["warnings"]), 1)
        self.assertEqual(dc.check(self.r, base="HEAD~1", change_text="tiny fix. docs: n/a")["warnings"], [])

    def test_duplicate_paragraph(self):
        para = "This is a long paragraph that explains the same fact in two places, " * 5
        self.w("docs/decisions/0002-y.md", "# Two\n\n" + para + "\n")
        text = open(os.path.join(self.r, "README.md")).read()
        self.w("README.md", text + "\n" + para + "\n")
        self.assertTrue(any("also in" in w for w in dc.check(self.r)["warnings"]))

    def test_stamp(self):
        p = os.path.join(self.r, "README.md")
        text = open(p).read()
        self.w("README.md", text.replace("| a |", "| new |"))
        self.assertTrue(dc.check(self.r)["errors"])
        dc.stamp(p, "table")
        self.assertEqual(dc.check(self.r)["errors"], [])
