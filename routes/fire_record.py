# routes/fire_record.py
from flask import Blueprint, request, jsonify
from models import db, FireRecord
import os

fire_record_bp = Blueprint('fire_record', __name__, url_prefix='/api')

# GET /api/fire-records - 获取所有记录
@fire_record_bp.route('/fire-records', methods=['GET'])
def get_fire_records():
    records = FireRecord.query.order_by(FireRecord.occurred_at.desc()).all()
    result = []
    for r in records:
        result.append({
            'id': r.id,
            'image_url': r.image_url,
            'location': r.location,
            'severity': r.severity,
            'occurred_at': r.occurred_at.isoformat(),
            'created_at': r.created_at.isoformat()
        })
    return jsonify(result), 200

# POST /api/fire-records - 添加记录
@fire_record_bp.route('/fire-records', methods=['POST'])
def add_fire_record():
    data = request.get_json()
    if not data or not data.get('image_url') or not data.get('location') or not data.get('severity') or not data.get('occurred_at'):
        return jsonify({'error': '缺少必要字段'}), 400

    record = FireRecord(
        image_url=data['image_url'],
        location=data['location'],
        severity=data['severity'],
        occurred_at=data['occurred_at']
    )
    db.session.add(record)
    db.session.commit()
    return jsonify({
        'id': record.id,
        'image_url': record.image_url,
        'location': record.location,
        'severity': record.severity,
        'occurred_at': record.occurred_at.isoformat()
    }), 201

# PATCH /api/fire-records/<id> - 更新记录
@fire_record_bp.route('/fire-records/<int:record_id>', methods=['PATCH'])
def update_fire_record(record_id):
    record = FireRecord.query.get(record_id)
    if not record:
        return jsonify({'error': '记录不存在'}), 404

    data = request.get_json()
    record.location = data.get('location', record.location)
    record.severity = data.get('severity', record.severity)
    record.occurred_at = data.get('occurred_at', record.occurred_at)

    db.session.commit()
    return jsonify({
        'id': record.id,
        'image_url': record.image_url,
        'location': record.location,
        'severity': record.severity,
        'occurred_at': record.occurred_at.isoformat()
    }), 200

# DELETE /api/fire-records/<id> - 删除记录
@fire_record_bp.route('/fire-records/<int:record_id>', methods=['DELETE'])
def delete_fire_record(record_id):
    record = FireRecord.query.get(record_id)
    if not record:
        return jsonify({'error': '记录不存在'}), 404

    db.session.delete(record)
    db.session.commit()
    return jsonify({'message': '删除成功'}), 200

# routes/fire_record.py
@fire_record_bp.route('/fire-records/batch', methods=['DELETE'])
def batch_delete_fire_records():
    ids = request.get_json().get('ids', [])
    if not ids:
        return jsonify({'error': '未选择记录'}), 400

    deleted_count = FireRecord.query.filter(FireRecord.id.in_(ids)).delete(synchronize_session=False)
    db.session.commit()
    return jsonify({'message': f'成功删除 {deleted_count} 条记录'}), 200