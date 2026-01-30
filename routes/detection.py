# routes/detection.py
from flask import Blueprint, request, jsonify, send_from_directory
import os
from datetime import datetime
from models import db, FireRecord
from services.detector import FireSmokeDetector
import cv2
import tempfile
import subprocess
import base64
import numpy as np

# ✅ 1. 定义 Blueprint
detection_bp = Blueprint('detection', __name__)

# ✅ 2. 初始化全局变量
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(os.path.dirname(BASE_DIR), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 使用单例检测器（已在 services/detector.py 中加载模型）
detector = FireSmokeDetector()

# ✅ 3. 图片检测接口（已集成自动记录）
@detection_bp.route('/detect', methods=['POST'])
def detect_fire_smoke():
    if 'image' not in request.files:
        return jsonify({"error": "请上传图片"}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({"error": "文件名为空"}), 400

    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"uploaded_{timestamp}.jpg"
        filepath = os.path.join(UPLOAD_FOLDER, filename)

        file.stream.seek(0)
        with open(filepath, 'wb') as f:
            f.write(file.read())

        # 使用单例检测器
        results = detector.detect_image(filepath)
        annotated_path, annotated_filename = detector.annotate_and_save(results, filepath)

        # 检查是否检测到火灾/烟雾
        boxes = results.boxes
        has_fire = False
        has_smoke = False
        for box in boxes:
            cls_id = int(box.cls[0])
            class_name = detector.model.names[cls_id]
            if class_name == 'fire':
                has_fire = True
            elif class_name == 'smoke':
                has_smoke = True

        # 如果检测到，自动保存记录
        if has_fire or has_smoke:
            host = request.host
            base_url = f"{'https' if request.is_secure else 'http'}://{host}"
            image_url = f"{base_url}/uploads/{annotated_filename}"
            severity = 'high' if has_fire else 'medium'
            record = FireRecord(
                image_url=image_url,
                location='图片检测',
                severity=severity,
                occurred_at=datetime.now()
            )
            db.session.add(record)
            db.session.commit()

        # 返回结果
        host = request.host
        base_url = f"{'https' if request.is_secure else 'http'}://{host}"
        annotated_image_url = f"{base_url}/uploads/{annotated_filename}"

        return jsonify({
            "success": True,
            "result": {
                "detected": has_fire or has_smoke,
                "fire": {"detected": has_fire, "confidence": 0.0},
                "smoke": {"detected": has_smoke, "confidence": 0.0},
                "message": "检测完成",
                "annotated_image_url": annotated_image_url
            }
        })

    except Exception as e:
        return jsonify({"error": f"检测失败: {str(e)}"}), 500


# ✅ 4. 视频检测接口（已集成自动记录）
@detection_bp.route('/detect_video', methods=['POST'])
def detect_fire_smoke_video():
    if 'video' not in request.files:
        return jsonify({"error": "请上传视频文件"}), 400

    file = request.files['video']
    if file.filename == '':
        return jsonify({"error": "文件名为空"}), 400

    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        video_filename = f"uploaded_{timestamp}.mp4"
        video_filepath = os.path.join(UPLOAD_FOLDER, video_filename)

        file.stream.seek(0)
        with open(video_filepath, 'wb') as f:
            f.write(file.read())

        cap = cv2.VideoCapture(video_filepath)
        if not cap.isOpened():
            return jsonify({"error": "无法打开视频文件"}), 500

        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        temp_dir = tempfile.mkdtemp()
        frame_count = 0
        detected_fire_or_smoke = False
        max_fire_conf = 0.0
        max_smoke_conf = 0.0

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame_count += 1
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = detector.detect_image_from_frame(frame_rgb)
            boxes = results.boxes

            for box in boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                class_name = detector.model.names[cls_id]
                if class_name == 'fire':
                    detected_fire_or_smoke = True
                    if conf > max_fire_conf:
                        max_fire_conf = conf
                elif class_name == 'smoke':
                    detected_fire_or_smoke = True
                    if conf > max_smoke_conf:
                        max_smoke_conf = conf

            annotated_frame = results.plot()
            frame_path = os.path.join(temp_dir, f"frame_{frame_count:06d}.jpg")
            cv2.imwrite(frame_path, annotated_frame)

        cap.release()

        # 合成视频
        output_video_filename = f"annotated_{timestamp}.mp4"
        output_video_path = os.path.join(UPLOAD_FOLDER, output_video_filename)

        cmd = [
            'ffmpeg',
            '-y',
            '-framerate', str(fps),
            '-i', os.path.join(temp_dir, 'frame_%06d.jpg'),
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            output_video_path
        ]
        subprocess.run(cmd, capture_output=True, text=True)

        # === 👇 关键：在这里添加自动记录逻辑（视频处理完成后）===
        if detected_fire_or_smoke:
            host = request.host
            base_url = f"{'https' if request.is_secure else 'http'}://{host}"
            video_url = f"{base_url}/uploads/{output_video_filename}"
            severity = 'high' if max_fire_conf > 0 else 'medium'
            record = FireRecord(
                image_url=video_url,  # 视频 URL 存入 image_url
                location='视频检测',
                severity=severity,
                occurred_at=datetime.now()
            )
            db.session.add(record)
            db.session.commit()

        # 返回结果
        host = request.host
        base_url = f"{'https' if request.is_secure else 'http'}://{host}"
        annotated_video_url = f"{base_url}/uploads/{output_video_filename}"

        message = "✅ 视频中未检测到火灾或烟雾"
        if max_fire_conf > 0 and max_smoke_conf > 0:
            message = "🔥⚠️ 视频中检测到火灾和烟雾！"
        elif max_fire_conf > 0:
            message = "🔥 视频中检测到火灾！"
        elif max_smoke_conf > 0:
            message = "⚠️ 视频中检测到烟雾！"

        return jsonify({
            "success": True,
            "result": {
                "detected": detected_fire_or_smoke,
                "fire": {"detected": max_fire_conf > 0, "max_confidence": max_fire_conf},
                "smoke": {"detected": max_smoke_conf > 0, "max_confidence": max_smoke_conf},
                "message": message,
                "annotated_video_url": annotated_video_url
            }
        })

    except Exception as e:
        return jsonify({"error": f"视频检测失败: {str(e)}"}), 500


# ✅ 5. 静态文件服务
@detection_bp.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)