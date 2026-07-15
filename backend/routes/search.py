"""
backend/routes/search.py
Blueprint: /api/search  — unified search endpoint (keyword / boolean / ranked).
"""
import time
from flask import Blueprint, jsonify, request
from backend.db import get_db
from backend.search import run_search

bp = Blueprint('search', __name__, url_prefix='/api/search')


@bp.get('/')
def search():
    """
    Query parameters:
      q          – search string (required)
      mode       – keyword | boolean | ranked  (default: keyword)
      category   – filter to one category
      year_from  – lower year bound (inclusive)
      year_to    – upper year bound (inclusive)
    """
    q         = request.args.get('q', '').strip()
    mode      = request.args.get('mode', 'keyword')
    category  = request.args.get('category') or None
    year_from = request.args.get('year_from') or None
    year_to   = request.args.get('year_to')   or None

    if not q:
        return jsonify({'error': 'query parameter q is required'}), 400

    if mode not in ('keyword', 'boolean', 'ranked'):
        return jsonify({'error': f'Unknown mode "{mode}"'}), 400

    try:
        year_from_int = int(year_from) if year_from is not None else None
        year_to_int = int(year_to) if year_to is not None else None
    except ValueError:
        return jsonify({'error': 'year_from and year_to must be valid integers'}), 400

    if year_from_int is not None and year_to_int is not None and year_from_int > year_to_int:
        return jsonify({'error': 'year_from cannot be greater than year_to'}), 400

    conn  = get_db()
    start = time.perf_counter()
    try:
        results = run_search(conn, q, mode=mode,
                             category=category,
                             year_from=year_from_int,
                             year_to=year_to_int)
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)

    return jsonify({
        'query':      q,
        'mode':       mode,
        'count':      len(results),
        'elapsed_ms': elapsed_ms,
        'results':    results,
    })
