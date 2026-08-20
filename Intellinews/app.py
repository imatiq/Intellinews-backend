import threading
from flask import Flask

# ------------------------- Imports -------------------------
from Intellinews.routes.role_routes import userRole_bp
from Intellinews.routes.user_routes import user_bp
from Intellinews.routes.category_routes import category_bp
from Intellinews.routes.site_routes import news_sites_bp
from Intellinews.routes.news_routes import news_bp
from Intellinews.routes.qa_routes import qa_bp
from Intellinews.routes.BookMark_routes import BookMark_bp
from Intellinews.Scrapping.RunAllScrapers import schedule_scrapers

def create_app():
    app = Flask(__name__)
    app.register_blueprint(user_bp, url_prefix="/api")
    app.register_blueprint(category_bp, url_prefix="/api")
    app.register_blueprint(news_sites_bp, url_prefix="/api")
    app.register_blueprint(news_bp, url_prefix="/api")
    app.register_blueprint(userRole_bp, url_prefix="/api")
    app.register_blueprint(qa_bp, url_prefix='/api')
    app.register_blueprint(BookMark_bp, url_prefix='/api')
    return app

# ------------------------- Main -------------------------
if __name__ == "__main__":
    threading.Thread(target=schedule_scrapers, daemon=True).start()
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
