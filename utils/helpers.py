# utils/helpers.py
from datetime import datetime
import os
from config import UPLOAD_FOLDER

def generate_timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S_%f")

def get_safe_path(filename):
    """防止路径遍历攻击"""
    return os.path.join(UPLOAD_FOLDER, os.path.basename(filename))