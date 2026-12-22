
from flask import Flask, send_from_directory, jsonify
from backend.models import db
from backend.config import Config
from backend.routes import event_bp

app = Flask(
    __name__,
    static_folder="frontend",
    static_url_path="/static"
)

# Database Configuration
app.config.from_object(Config)

# Initialize Database
db.init_app(app)

# Register Event API
app.register_blueprint(event_bp)

# Create Database Tables
with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return send_from_directory("frontend", "index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "success",
        "message": "EventSync Application is Running!"
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
