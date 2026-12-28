"""scripts/news_query.py: each operator, and each syntax it must refuse.

Run: python3 -m unittest discover -s tests
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
from news_query import Query, QuerySyntaxError, searchable  # noqa: E402


class QueryTest(unittest.TestCase):

    def check(self, query, matching=(), other=()):
        parsed = Query(query)
        for expected, texts in ((True, matching), (False, other)):
            for text in texts:
                with self.subTest(query=query, text=text):
                    self.assertIs(expected, parsed.matches(searchable(*([text] if isinstance(text, str) else text))))

    def test_word_is_whole_without_case_nor_accents(self):
        self.check("Hisense", ["HISENSE dévoile", "l’Hisense U8", "(hisense)", "Hisense™"], ["Hisenses", "Le TCL", ""])
        self.check("téléviseur", ["Un TELEVISEUR", "te\u0301le\u0301viseur"], ["téléviseurs"])
        self.check("coeur", ["Au cœur de"])

    def test_expression_is_consecutive_whole_words(self):
        self.check('"lave-linge"', ["Le lave-linge", "un Lave linge"], ["linge lave", "lave-linges", "lave le linge"])
        self.check('"TV LG"', ["La TV LG C6"], ["TV LGE", "LG TV"])

    def test_implicit_and(self):
        self.check('Samsung "Galaxy S27"', ["Galaxy S27 : Samsung confirme"], ["Samsung S27 Galaxy", "Galaxy S27"])

    def test_title_and_description_are_read_together_but_not_an_expression_across_them(self):
        self.check("Apple iPhone", [("Apple annonce", "Un iPhone"), ("Apple iPhone", None)], [("Apple", None)])
        self.check('"Apple Watch"', [("Titre", "Une Apple Watch")], [("Chez Apple", "Watch the video")])

    def test_or_in_parentheses(self):
        self.check("Apple (iPhone OR iPad OR \"Apple Watch\")", ["iPad d'Apple", "Une Apple Watch"],
                   ["Apple", "iPhone", "tarte or Apple"])
        self.check('("LG OLED" OR "LG Gram")', ["Le LG Gram Pro"], ["LG"])

    def test_nested_parentheses(self):
        self.check("(Sony (Bravia OR Xperia)) OLED", ["Sony Bravia OLED"], ["Sony OLED", "Sony Bravia"])
        self.check("Sony ((Bravia OLED) OR Xperia)", ["Sony Xperia", "Sony Bravia OLED"], ["Sony Bravia"])

    def test_exclusion(self):
        self.check('Candy (four OR Haier) -"Candy Crush"', ["Candy : un four"], ["Candy Crush au four", "Candy"])
        self.check("Falcon -Dassault", ["Falcon"], ["Falcon de Dassault"])
        self.check("Falcon -(Dassault OR avion)", ["Falcon"], ["Un avion Falcon"])

    def test_unsupported_syntax_is_refused(self):
        for query in ("", "  ", '""', '"-"', '"Samsung', 'Samsung"', "(Samsung", "Samsung)", "()", "Samsung ()",
                      "Samsung OR Apple", "(Samsung OR)", "(OR Samsung)", "(Samsung OR OR Apple)", "OR", "Samsung OR",
                      "(Samsung Galaxy OR Apple)", "(Samsung OR Apple Galaxy)", "(Samsung OR -Apple)",
                      "-Samsung", "Samsung -", "Samsung - Apple", "Samsung --Apple", "lave-linge", "Samsung*",
                      "Samsung AND Apple", "Samsung NOT Apple", "(Samsung or Apple)", "sourcelang:french",
                      'near10:"Samsung Apple"', 'title:Samsung', "“Samsung”", "«Samsung»", "Samsung, Apple",
                      "Samsung|Apple", "l'iPhone", 'Samsung"Galaxy"', "+Samsung"):
            with self.subTest(query=query), self.assertRaises(QuerySyntaxError):
                Query(query)


if __name__ == "__main__":
    unittest.main()
