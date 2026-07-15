"""
backend/routes/papers.py
Blueprint: /api/papers  — individual paper lookup and database stats.
"""
from flask import Blueprint, jsonify, abort
from backend.db import get_db, query, query_one, scalar

bp = Blueprint('papers', __name__, url_prefix='/api/papers')


@bp.get('/')
def list_papers():
    """Return all papers ordered by citations (lightweight list)."""
    rows = query(
        "SELECT id, title, authors, year, journal, category, citations "
        "FROM papers ORDER BY citations DESC"
    )
    return jsonify(rows)


@bp.get('/<int:paper_id>')
def get_paper(paper_id: int):
    """Return one paper plus up to 5 related papers in the same category."""
    paper = query_one("SELECT * FROM papers WHERE id = ?", (paper_id,))
    if paper is None:
        abort(404, description=f"Paper {paper_id} not found")

    related = query(
        "SELECT id, title, authors, year, journal, category, citations "
        "FROM papers WHERE category = ? AND id != ? ORDER BY citations DESC LIMIT 5",
        (paper['category'], paper_id),
    )
    return jsonify({'paper': paper, 'related': related})


@bp.get('/stats')
def stats():
    """Return collection-level statistics."""
    total    = scalar("SELECT COUNT(*) FROM papers")
    cats     = query("SELECT category, COUNT(*) AS cnt FROM papers GROUP BY category ORDER BY cnt DESC")
    years    = query("SELECT year, COUNT(*) AS cnt FROM papers GROUP BY year ORDER BY year")
    year_min = scalar("SELECT MIN(year) FROM papers")
    year_max = scalar("SELECT MAX(year) FROM papers")
    return jsonify({
        'total':      total,
        'year_min':   year_min,
        'year_max':   year_max,
        'categories': cats,
        'years':      years,
    })
