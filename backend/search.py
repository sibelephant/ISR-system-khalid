"""
backend/search.py
Three search strategies: keyword (LIKE), boolean (AND/OR/NOT), ranked (TF-IDF).
All functions receive an open db connection so they are independent of Flask context
and can be called from the evaluation module without an active request.
"""
import math
import re
import sqlite3


# ── Helpers ───────────────────────────────────────────────────────────────────

def _apply_filters(where: str, params: list, category, year_from, year_to) -> tuple[str, list]:
    if category:
        where += " AND category = ?"
        params.append(category)
    if year_from:
        where += " AND year >= ?"
        params.append(year_from)
    if year_to:
        where += " AND year <= ?"
        params.append(year_to)
    return where, params


def _rows(conn: sqlite3.Connection, sql: str, params: list) -> list[dict]:
    conn.row_factory = sqlite3.Row
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def _search_condition(term: str) -> tuple[str, list]:
    like = f"%{term}%"
    cond = "(title LIKE ? OR abstract LIKE ? OR keywords LIKE ? OR authors LIKE ?)"
    return cond, [like, like, like, like]


def _query_terms(query: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9+#.-]*", query.lower())


def _text_terms(text: str) -> list[str]:
    return _query_terms(text or "")


# ── Search strategies ─────────────────────────────────────────────────────────

def keyword_search(
    conn: sqlite3.Connection,
    query: str,
    category=None,
    year_from=None,
    year_to=None,
) -> list[dict]:
    """
    Match every query term against title, abstract, keywords, and authors
    using LIKE. Results are ordered by citation count descending.
    """
    terms = query.strip().split()
    if not terms:
        return []

    conditions, params = [], []
    for term in terms:
        conditions.append(
            "(title LIKE ? OR abstract LIKE ? OR keywords LIKE ? OR authors LIKE ?)"
        )
        like = f"%{term}%"
        params.extend([like, like, like, like])

    where = " AND ".join(conditions)
    where, params = _apply_filters(where, params, category, year_from, year_to)
    sql = f"SELECT * FROM papers WHERE {where} ORDER BY citations DESC"
    return _rows(conn, sql, params)


def boolean_search(
    conn: sqlite3.Connection,
    query: str,
    category=None,
    year_from=None,
    year_to=None,
) -> list[dict]:
    """
    Evaluate a boolean query with AND / OR / NOT, parentheses, and standard
    precedence: NOT first, then AND, then OR.
    Example: 'neural AND (network OR transformer) NOT image'
    """
    tokens = _boolean_tokens(query)
    if not tokens:
        return []

    parser = _BooleanParser(tokens)
    where, params = parser.parse()

    where, params = _apply_filters(f"({where})", params, category, year_from, year_to)
    sql = f"SELECT * FROM papers WHERE {where} ORDER BY citations DESC"
    return _rows(conn, sql, params)


def _boolean_tokens(query: str) -> list[str]:
    parts = re.split(r'(\(|\)|\bAND\b|\bOR\b|\bNOT\b)', query, flags=re.IGNORECASE)
    tokens = []
    for part in parts:
        token = part.strip()
        if not token:
            continue
        upper = token.upper()
        tokens.append(upper if upper in {'AND', 'OR', 'NOT'} or token in {'(', ')'} else token)

    normalized = []
    for token in tokens:
        if token == 'NOT' and normalized and normalized[-1] not in {'AND', 'OR', 'NOT', '('}:
            normalized.append('AND')
        normalized.append(token)
    return normalized


class _BooleanParser:
    def __init__(self, tokens: list[str]):
        self.tokens = tokens
        self.pos = 0

    def parse(self) -> tuple[str, list]:
        expr, params = self._parse_or()
        if self._peek() is not None:
            raise ValueError(f"Unexpected token: {self._peek()}")
        return expr, params

    def _parse_or(self) -> tuple[str, list]:
        left_sql, left_params = self._parse_and()
        while self._match('OR'):
            right_sql, right_params = self._parse_and()
            left_sql = f"({left_sql} OR {right_sql})"
            left_params.extend(right_params)
        return left_sql, left_params

    def _parse_and(self) -> tuple[str, list]:
        left_sql, left_params = self._parse_not()
        while self._match('AND'):
            right_sql, right_params = self._parse_not()
            left_sql = f"({left_sql} AND {right_sql})"
            left_params.extend(right_params)
        return left_sql, left_params

    def _parse_not(self) -> tuple[str, list]:
        if self._match('NOT'):
            sql, params = self._parse_not()
            return f"(NOT {sql})", params
        return self._parse_primary()

    def _parse_primary(self) -> tuple[str, list]:
        token = self._peek()
        if token is None:
            raise ValueError("Expected search term")
        if self._match('('):
            sql, params = self._parse_or()
            if not self._match(')'):
                raise ValueError("Missing closing parenthesis")
            return f"({sql})", params
        if token in {'AND', 'OR', 'NOT', ')'}:
            raise ValueError(f"Expected search term, got {token}")
        self.pos += 1
        return _search_condition(token)

    def _peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _match(self, token: str) -> bool:
        if self._peek() == token:
            self.pos += 1
            return True
        return False


def ranked_search(
    conn: sqlite3.Connection,
    query: str,
    category=None,
    year_from=None,
    year_to=None,
) -> list[dict]:
    """
    TF-IDF ranking:
      - title match  → weight 3
      - keyword match → weight 2
      - abstract match → weight 1
      - log-citation boost (0.1 factor)
    """
    terms = _query_terms(query)
    if not terms:
        return []

    conditions, params = [], []
    for term in terms:
        cond, cond_params = _search_condition(term)
        conditions.append(cond)
        params.extend(cond_params)

    where = "(" + " OR ".join(conditions) + ")"
    where, params = _apply_filters(where, params, category, year_from, year_to)
    candidates = _rows(conn, f"SELECT * FROM papers WHERE {where}", params)
    if not candidates:
        return []

    total_docs = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    idf = {}
    for term in terms:
        like = f"%{term}%"
        df = conn.execute(
            """
            SELECT COUNT(*) FROM papers
            WHERE title LIKE ? OR abstract LIKE ? OR keywords LIKE ? OR authors LIKE ?
            """,
            (like, like, like, like),
        ).fetchone()[0]
        idf[term] = math.log((total_docs + 1) / (df + 1)) + 1

    scored = []
    for paper in candidates:
        score = 0.0
        title_words = _text_terms(paper['title'])
        kw_words    = _text_terms(paper['keywords'])
        abs_words   = _text_terms(paper['abstract'])

        for term in terms:
            tf = (
                title_words.count(term) * 3
                + kw_words.count(term) * 2
                + abs_words.count(term)
            )
            score += tf * idf[term]

        score += math.log1p(paper.get('citations', 0)) * 0.1
        paper['score'] = round(score, 3)
        scored.append(paper)

    scored.sort(key=lambda p: p['score'], reverse=True)
    return scored


# ── Dispatcher ────────────────────────────────────────────────────────────────

MODES = {
    'keyword': keyword_search,
    'boolean': boolean_search,
    'ranked':  ranked_search,
}


def run_search(
    conn: sqlite3.Connection,
    query: str,
    mode: str = 'keyword',
    category=None,
    year_from=None,
    year_to=None,
) -> list[dict]:
    """Dispatch to the correct search strategy by mode name."""
    fn = MODES.get(mode, keyword_search)
    return fn(conn, query, category, year_from, year_to)
