# config.py
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
MODEL_PATH = os.path.join(BASE_DIR, 'model', 'weights', 'best.pt')

# 确保目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# MySQL 配置（用于用户系统）
DB_USER = 'root'
DB_PASSWORD = 'Myj159676'
DB_HOST = 'localhost'
DB_PORT = 3306
DB_NAME = 'fire_prediction'

SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"