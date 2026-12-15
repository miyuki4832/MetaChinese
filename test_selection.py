import unittest
from build_selection import DOCS, load, markdown, render


class SelectionGuide(unittest.TestCase):
    def test_history_and_status(self):
        notes, versions = load()
        entries = {n["character"]: n for n in notes}
        self.assertEqual(len(entries), 35)
        self.assertEqual({n["character"] for n in notes if n["review"] == "open"}, set("行杲退視炙逐死易山朏熯"))
        for ch, path in {"耳": "水·泉耳", "自": "金·戈自", "至": "·同·至", "直": "直", "折": "析折"}.items():
            self.assertEqual("".join(h[1] for h in entries[ch]["history"]), path)
        self.assertEqual([v["count"] for v in versions[:2]], [21, 14])
        self.assertEqual(versions[-1]["count"], 35)

    def test_public_outputs(self):
        records = load()
        for file, expected in [("README.md", markdown(*records)), ("index.html", render(*records))]:
            text = (DOCS / file).read_text(encoding="utf-8")
            self.assertEqual(text, expected)
            self.assertNotRegex(text, r"(?i)(?:file:|[a-z]:[\\/](?!/)|raw_path|localhost|127\.0\.0\.1|research_engineering)")
            self.assertNotIn("{{", text)
