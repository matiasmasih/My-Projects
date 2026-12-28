"""
ShopMate - Application Entry Point
"""
import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    # use_reloader=False -> single process, so the scheduler starts once.
    # Set FLASK_ENV=development in .env for debug mode locally.
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT") or 5000),
        debug=app.config.get("DEBUG", False),
        use_reloader=False,
    )
