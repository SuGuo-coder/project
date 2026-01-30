# routes/camera.py
from flask import Blueprint, request, jsonify
from models import db, Camera

camera_bp = Blueprint('camera', __name__, url_prefix='/api')

# GET /api/cameras - 获取所有摄像头
@camera_bp.route('/cameras', methods=['GET'])
def get_cameras():
    cameras = Camera.query.all()
    result = []
    for cam in cameras:
        result.append({
            'id': cam.id,
            'name': cam.name,
            'location': cam.location,
            'stream_url': cam.stream_url,
            'group': cam.group,
            'status': cam.status,
            'created_at': cam.created_at.isoformat() if cam.created_at else None
        })
    return jsonify(result), 200

# POST /api/cameras - 添加摄像头
@camera_bp.route('/cameras', methods=['POST'])
def add_camera():
    data = request.get_json()
    if not data or not data.get('name') or not data.get('location'):
        return jsonify({'error': '名称和位置不能为空'}), 400

    camera = Camera(
        name=data['name'],
        location=data['location'],
        stream_url=data.get('stream_url'),
        group=data.get('group'),
        status=data.get('status', 'offline')
    )
    db.session.add(camera)
    db.session.commit()

    return jsonify({
        'id': camera.id,
        'name': camera.name,
        'location': camera.location,
        'stream_url': camera.stream_url,
        'group': camera.group,
        'status': camera.status
    }), 201

# PATCH /api/cameras/<id> - 更新摄像头
@camera_bp.route('/cameras/<int:camera_id>', methods=['PATCH'])
def update_camera(camera_id):
    camera = Camera.query.get(camera_id)
    if not camera:
        return jsonify({'error': '摄像头不存在'}), 404

    data = request.get_json()
    if not data:
        return jsonify({'error': '无更新数据'}), 400

    camera.name = data.get('name', camera.name)
    camera.location = data.get('location', camera.location)
    camera.stream_url = data.get('stream_url', camera.stream_url)
    camera.group = data.get('group', camera.group)
    camera.status = data.get('status', camera.status)

    db.session.commit()
    return jsonify({
        'id': camera.id,
        'name': camera.name,
        'location': camera.location,
        'stream_url': camera.stream_url,
        'group': camera.group,
        'status': camera.status
    }), 200

# DELETE /api/cameras/<id> - 删除摄像头
@camera_bp.route('/cameras/<int:camera_id>', methods=['DELETE'])
def delete_camera(camera_id):
    camera = Camera.query.get(camera_id)
    if not camera:
        return jsonify({'error': '摄像头不存在'}), 404

    db.session.delete(camera)
    db.session.commit()
    return jsonify({'message': '删除成功'}), 200