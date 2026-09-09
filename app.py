import os
from flask import Flask
from dotenv import load_dotenv
from routes.views import views_bp
from routes.api import api_bp
from services.database import init_db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, '.env'))

app = Flask(__name__,
            template_folder=os.path.join(BASE_DIR, 'templates'),
            static_folder=os.path.join(BASE_DIR, 'static'))
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "check-dev-key-change-in-prod")
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100MB

app.register_blueprint(views_bp)
app.register_blueprint(api_bp)

init_db()

if __name__ == "__main__":
    print("\n  Check is running → http://localhost:5002\n")
    app.run(host="127.0.0.1", port=5002, debug=True)
