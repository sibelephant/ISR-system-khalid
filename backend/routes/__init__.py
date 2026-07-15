# routes package
from backend.routes.papers   import bp as papers_bp
from backend.routes.search   import bp as search_bp
from backend.routes.evaluate import bp as evaluate_bp

__all__ = ['papers_bp', 'search_bp', 'evaluate_bp']
