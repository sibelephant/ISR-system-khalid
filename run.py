"""
run.py  — development entry-point.
Usage:
    python run.py
or via Flask CLI:
    flask --app run:app run --debug
"""
from backend.app_factory import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
