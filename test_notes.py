import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from notes import analyze, links, scan


class Reading(unittest.TestCase):
    def test_files(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("а/Б.MD", ".git/x.md", "a.txt"):
                path = root / name
                path.parent.mkdir(exist_ok=True)
                path.write_text("текст", encoding="utf-8-sig")
            self.assertEqual(scan(root), {"а/Б.MD": "текст"})

    def test_links(self):
        body = r"""[[ А#часть|текст]] [[б/В.md]] [[#тут]]
`[[код]]` \[[пример]]
~~~md
[[код]]
~~~
[[Г]]"""
        self.assertEqual(list(links(body)), ["А", "б/В.md", "Г"])


class Graph(unittest.TestCase):
    def test_resolution(self):
        data = analyze({"а/x.md": "[[X]] [[б/x]] [[б/x.md]]",
                        "б/x.md": "", "я.md": "[[x]] [[нет]] [[я]]"})
        self.assertEqual(data["edges"], [("а/x.md", "б/x.md")])
        self.assertEqual(data["isolated"], ["я.md"])
        self.assertEqual(data["missing"], [["я.md", "нет"]])
        self.assertEqual(data["ambiguous"], [["я.md", "x", ["а/x.md", "б/x.md"]]])

    def test_duplicates(self):
        data = analyze({"X.md": "а", "a/x.md": "", "z.md": "а\n", "b.md": " "})
        self.assertEqual(data["sameName"], [["X.md", "a/x.md"]])
        self.assertEqual(data["sameText"], [["X.md", "z.md"]])
