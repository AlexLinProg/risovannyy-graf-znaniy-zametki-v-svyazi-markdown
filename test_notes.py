import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from notes import links, scan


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
