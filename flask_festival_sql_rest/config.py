import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("SQLALCHEMY_DATABASE_URI", "mysql+pymysql://root:password@127.0.0.1:3306/festival")
    SQLALCHEMY_ECHO = False
    JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
    PORT = int(os.getenv("PORT", "5000"))
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"

