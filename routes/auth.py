# routes/auth.py
import os
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Blueprint, request, jsonify
from werkzeug.security import check_password_hash
from models import db, User

# ========== 蓝图和配置 ==========
auth_bp = Blueprint('auth', __name__, url_prefix='/api')

# 头像上传配置
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'uploads', 'avatars')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ========== 登录接口 ==========
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': '邮箱和密码不能为空'}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({'error': '邮箱或密码错误'}), 401

    return jsonify({
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'avatar_url': user.avatar_url  # 👈 如果你已添加 avatar_url 字段
        }
    }), 200


# ========== 注册接口 ==========
@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not data.get('name') or not data.get('email') or not data.get('password'):
        return jsonify({'error': '缺少必要字段'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': '该邮箱已被注册'}), 409

    user = User(name=data['name'], email=data['email'])
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()

    return jsonify({'message': '注册成功！'}), 201


# ========== 个人资料更新 ==========
@auth_bp.route('/profile', methods=['PATCH'])
def update_profile():
    data = request.get_json()
    user_id = data.get('user_id')
    name = data.get('name')
    email = data.get('email')

    if not user_id or not name or not email:
        return jsonify({'error': '缺少必要字段'}), 400

    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': '用户不存在'}), 404

    existing = User.query.filter(User.email == email, User.id != user_id).first()
    if existing:
        return jsonify({'error': '该邮箱已被其他用户使用'}), 409

    user.name = name
    user.email = email
    db.session.commit()

    return jsonify({
        'message': '资料更新成功',
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'avatar_url': user.avatar_url
        }
    }), 200


# ========== 头像上传接口 ==========
@auth_bp.route('/avatar', methods=['POST'])
def upload_avatar():
    user_id = request.form.get('user_id')
    if not user_id:
        return jsonify({'error': '缺少用户ID'}), 400

    if 'avatar' not in request.files:
        return jsonify({'error': '未选择文件'}), 400

    file = request.files['avatar']
    if file.filename == '':
        return jsonify({'error': '文件名为空'}), 400

    if file and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"avatar_{user_id}_{timestamp}.{ext}"
        safe_filename = secure_filename(filename)
        filepath = os.path.join(UPLOAD_FOLDER, safe_filename)

        file.save(filepath)

        host = request.host
        base_url = f"{'https' if request.is_secure else 'http'}://{host}"
        avatar_url = f"{base_url}/uploads/avatars/{safe_filename}"

        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': '用户不存在'}), 404

        user.avatar_url = avatar_url
        db.session.commit()

        return jsonify({'avatar_url': avatar_url}), 200
    

    return jsonify({'error': '仅支持 JPG/PNG 格式'}), 400