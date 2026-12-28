"""The `newsQuery` of a brand, evaluated locally on the title and description of an article.

Syntax, the part of GDELT's that the referential uses:
  Samsung                 a word: letters and digits only
  "lave-linge"            an expression between straight quotes, for anything else than a plain word
  Samsung "Galaxy S27"    every term must match (implicit AND)
  (iPhone OR iPad)        one of the terms must match; OR goes inside parentheses
  -"Candy Crush"          the article is refused when the term matches

Whole words are compared, without case nor accents; punctuation separates words, so "lave-linge" also matches
"lave linge". There is no plural nor stem: téléviseur does not match téléviseurs.
Anything else (field:value, *, AND, NOT, lower-case or, curly quotes...) raises QuerySyntaxError: a query this
module does not understand must show as an error, never as "no article".
"""
import re
import unicodedata

TOKEN = re.compile(r'\s*(?:(?P<paren>[()])|(?P<minus>-)(?=["(\w])|"(?P<phrase>[^"]*)"|(?P<word>[^\W_]+)(?=[\s()]|$))')
RESERVED = {"or", "and", "not"}


class QuerySyntaxError(ValueError):
    """The query uses a syntax this module does not evaluate."""


def searchable(*texts):
    """What Query.matches reads, computed once per article. "|" is never in words(): an expression cannot
    start in the title and end in the description."""
    return "|".join(words(text) for text in texts if isinstance(text, str))


def words(text):
    """The words of text, lower-cased without accents, each surrounded by spaces: " lave linge "."""
    text = text.casefold().replace("œ", "oe").replace("æ", "ae")
    text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))
    return " " + " ".join(re.findall(r"[^\W_]+", text)) + " "


def _tokens(query):
    tokens, position, end = [], 0, len(query.rstrip())
    while position < end:
        match = TOKEN.match(query, position)
        if match is None:
            raise QuerySyntaxError(f"unsupported syntax at {query[position:].strip()[:30]!r}")
        tokens.append((match.lastgroup, match[match.lastgroup]))
        position = match.end()
    return tokens


class Query:
    """A parsed newsQuery: `Query(text).matches(searchable(title, description))`."""

    def __init__(self, text):
        self._rest = _tokens(text)[::-1]
        self._test = self._sequence(nested=False)

    def matches(self, searchable_text):
        return self._test(searchable_text)

    def _sequence(self, nested):
        """Terms up to the closing parenthesis (nested) or the end, joined either by AND or by OR."""
        wanted, excluded, joined_by_or = [], [], set()
        while self._rest and self._rest[-1] != ("paren", ")"):
            if wanted or excluded:
                is_or = self._rest[-1] == ("word", "OR")
                joined_by_or.add(is_or)
                if is_or:
                    self._rest.pop()
            minus = bool(self._rest) and self._rest[-1][0] == "minus"
            if minus:
                self._rest.pop()
            (excluded if minus else wanted).append(self._term())
        if nested:
            if not self._rest:
                raise QuerySyntaxError("a parenthesis is not closed")
            self._rest.pop()
        elif self._rest:
            raise QuerySyntaxError("a parenthesis is closed but not opened")
        if not wanted:
            raise QuerySyntaxError("no term to look for")
        if True in joined_by_or:
            if not nested:
                raise QuerySyntaxError("OR goes inside parentheses")
            if False in joined_by_or or excluded:
                raise QuerySyntaxError("OR cannot be mixed with AND or an exclusion in the same parentheses")
            return lambda text: any(test(text) for test in wanted)
        return lambda text: all(test(text) for test in wanted) and not any(test(text) for test in excluded)

    def _term(self):
        kind, value = self._rest.pop() if self._rest else (None, "the end")
        if (kind, value) == ("paren", "("):
            return self._sequence(nested=True)
        if kind == "word" and value.lower() in RESERVED:
            raise QuerySyntaxError(f'{value} is not a term here (write "{value.lower()}" to look for the word)')
        if kind not in ("word", "phrase"):
            raise QuerySyntaxError(f"a term is missing before {value}")
        expression = words(value)
        if not expression.strip():
            raise QuerySyntaxError("empty expression")
        return lambda text: expression in text
