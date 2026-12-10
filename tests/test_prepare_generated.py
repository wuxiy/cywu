import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "prepare_generated.py"
spec = importlib.util.spec_from_file_location("prepare_generated", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PrepareGeneratedTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.site = Path(self.temp.name)
        for directory in ("content/posts", "data/posts", "data/comments"):
            (self.site / directory).mkdir(parents=True)
        (self.site / "content/about.md").write_text("fallback", encoding="utf-8")

    def issue(self, number=1, author="wuxiy", labels=None, url=None):
        labels = ["published", "技术"] if labels is None else labels
        url = url or f"https://github.com/wuxiy/cywu/issues/{number}"
        path = self.site / "content/posts" / f"issue-{number}.md"
        path.write_text(
            f'+++\ntitle = "测试"\nauthor = "{author}"\ntags = {json.dumps(labels)}\n'
            f'canonicalURL = "{url}"\nissueURL = "{url}"\nshowToc = true\n\n'
            f'[params]\ncontentKey = "issue-{number}"\ncommentsKey = "issue-{number}"\n+++\n\n正文\n',
            encoding="utf-8",
        )
        for data_dir in ("posts", "comments"):
            (self.site / "data" / data_dir / f"issue-{number}.json").write_text("{}", encoding="utf-8")
        return path

    def prepare(self):
        module.prepare(self.site, "wuxiy", "cywu")

    def test_valid_article_preserves_public_tags_and_removes_control_tags(self):
        path = self.issue()
        self.prepare()
        text = path.read_text(encoding="utf-8")
        self.assertIn('tags = ["技术"]', text)
        self.assertIn('author = "吴天 · Cy Wu"', text)
        self.assertNotIn("canonicalURL", text)
        self.assertEqual((self.site / "content/about.md").read_text(), "fallback")

    def test_about_issue_replaces_only_about_fallback(self):
        path = self.issue(labels=["published", "about"])
        self.prepare()
        self.assertFalse(path.exists())
        about = (self.site / "content/about.md").read_text(encoding="utf-8")
        self.assertIn('url = "/about/"', about)
        self.assertIn("hideMeta = true", about)
        self.assertIn("showToc = false", about)

    def test_foreign_author_fails_closed(self):
        self.issue(author="somebody-else")
        with self.assertRaisesRegex(ValueError, "not authored"):
            self.prepare()

    def test_unpublished_issue_fails_closed(self):
        self.issue(labels=["技术"])
        with self.assertRaisesRegex(ValueError, "published label"):
            self.prepare()

    def test_foreign_issue_url_fails_closed(self):
        self.issue(url="https://github.com/another/repo/issues/1")
        with self.assertRaisesRegex(ValueError, "unexpected URL"):
            self.prepare()

    def test_duplicate_about_fails_before_modifying_files(self):
        first = self.issue(1, labels=["published", "about"])
        self.issue(2, labels=["published", "about"])
        with self.assertRaisesRegex(ValueError, "Only one"):
            self.prepare()
        self.assertTrue(first.exists())
        self.assertEqual((self.site / "content/about.md").read_text(), "fallback")


if __name__ == "__main__":
    unittest.main()
