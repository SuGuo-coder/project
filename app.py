# app.py
# ===== 必须放在最顶部！在任何 import 之前 =====
import os
import sys

# 解决 PyTorch/OpenMP DLL 冲突（关键！）
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

# ===== 新增：资源路径工具函数（用于 PyInstaller 打包）=====
def resource_path(relative_path):
    """ 获取 PyInstaller 打包后的资源绝对路径 """
    try:
        # PyInstaller 打包后会设置 _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # 开发环境：使用当前脚本所在目录
        base_path = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)

# ===== 预加载 threading 驱动（解决 async_mode 问题）=====
if getattr(sys, 'frozen', False):
    try:
        import engineio.async_drivers.threading
    except ImportError:
        pass

# ===== 正常导入其他模块（必须在环境变量设置之后！）=====
from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO
from config import SQLALCHEMY_DATABASE_URI
from models import db
from routes.auth import auth_bp
from routes.detection import detection_bp
from routes.realtime import register_socketio_events
from routes.camera import camera_bp  
from routes.fire_record import fire_record_bp

def create_app():
    app = Flask(__name__)
    
    # ✅ 只创建一次 socketio，并指定 threading 模式
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
    
    app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    CORS(app)
    db.init_app(app)
    
    # 注册蓝图
    app.register_blueprint(auth_bp, url_prefix='/api')
    app.register_blueprint(detection_bp)
    app.register_blueprint(camera_bp)
    app.register_blueprint(fire_record_bp)

    # 上传文件路由
    @app.route('/uploads/avatars/<filename>')
    def uploaded_avatar(filename):
        upload_dir = os.path.join(app.root_path, 'uploads', 'avatars')
        return send_from_directory(upload_dir, filename)
    
    @app.route('/uploads/fire_images/<filename>')
    def uploaded_fire_image(filename):
        upload_dir = os.path.join(app.root_path, 'uploads', 'fire_images')
        return send_from_directory(upload_dir, filename)    

    # ===== 服务前端静态文件（兼容打包和开发）=====
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        # 使用 resource_path 获取 dist 目录
        dist_dir = resource_path("my-vue-app/dist")
        full_path = os.path.join(dist_dir, path)
        
        if path and os.path.exists(full_path):
            return send_from_directory(dist_dir, path)
        else:
            return send_from_directory(dist_dir, 'index.html')

    # 注册 SocketIO 事件
    register_socketio_events(socketio)

    # 初始化数据库
    with app.app_context():
        db.create_all()

    # 将 resource_path 挂到 app 上，供其他模块使用
    app.resource_path = resource_path

    return app, socketio

if __name__ == '__main__':
    app, socketio = create_app()
    socketio.run(app, host='0.0.0.0', port=5000)