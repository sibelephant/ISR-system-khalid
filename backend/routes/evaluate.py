"""
backend/routes/evaluate.py
Blueprint: /api/evaluate  — run IR metrics against all benchmark queries.
"""
from flask import Blueprint, jsonify
from backend.db import get_db, query, scalar
from backend.search import keyword_search
from backend.metrics import evaluate_query, mean_metrics

bp = Blueprint('evaluate', __name__, url_prefix='/api/evaluate')


@bp.get('/')
def run_evaluation():
    """
    For each benchmark query stored in the `queries` table:
      1. Retrieve the ground-truth relevant paper ids from `relevance_judgments`.
      2. Run keyword_search (top-20 results).
      3. Compute P@5, P@10, Recall, F1, AP, nDCG@10.
    Then aggregate into MAP, mean-P@10, mean-Recall, mean-F1, mean-nDCG.
    """
    conn = get_db()
    queries = query("SELECT * FROM queries")

    per_query = []
    rows_out = []

    for q in queries:
        qid   = q['id']
        qtext = q['query_text']

        rel_rows = query(
            "SELECT paper_id FROM relevance_judgments WHERE query_id=? AND relevant=1",
            (qid,),
        )
        relevant_ids = {r['paper_id'] for r in rel_rows}

        retrieved = keyword_search(conn, qtext)[:20]
        retrieved_ids = [p['id'] for p in retrieved]

        metrics = evaluate_query(retrieved_ids, relevant_ids)
        per_query.append(metrics)

        rows_out.append({
            'query_id':   qid,
            'query_text': qtext,
            'retrieved':  len(retrieved_ids),
            'relevant':   len(relevant_ids),
            **metrics,
        })

    summary = mean_metrics(per_query)

    return jsonify({
        'summary': summary,
        'queries': rows_out,
    })
