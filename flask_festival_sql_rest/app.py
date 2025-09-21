from flask import Flask
from config import Config
from db import Base, engine
from routes.users import bp as users_bp
from routes.sessions import bp as sessions_bp
from routes.festivals import bp as festivals_bp
from routes.performances import bp as performances_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.register_blueprint(users_bp)
    app.register_blueprint(sessions_bp)
    app.register_blueprint(festivals_bp)
    app.register_blueprint(performances_bp)

    @app.get("/")
    def root():
        return {"message": "Flask Festival RESTful API (MySQL) is running"}

    return app

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    app = create_app()
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)

