# routes/realtime.py
from flask import request 
from flask_socketio import emit
from services.detector import FireSmokeDetector
import base64
import numpy as np
import cv2
from PIL import Image as PILImage
from models import db, FireRecord
from datetime import datetime, timedelta
import os                   

detector = FireSmokeDetector()

# 👇 新增：全局字典，用于1分钟去重
last_upload_time = {}

def register_socketio_events(socketio):
    @socketio.on('frame')
    def handle_frame(data):
        try:
            # 解码 Base64 图像
            camera_id = data.get('camera_id', 'default')
            header, encoded = data['image'].split(',', 1)
            img_data = base64.b64decode(encoded)
            nparr = np.frombuffer(img_data, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if frame is None:
                emit('result', {'error': '图像解码失败'})
                return

            # 转为 PIL
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = PILImage.fromarray(frame_rgb)

            # 检测
            results = detector.model(pil_img, device='cpu', conf=0.3, imgsz=640)
            annotated_frame = results[0].plot()

            # 转回 Base64
            _, buffer = cv2.imencode('.jpg', annotated_frame[:, :, ::-1])
            jpg_as_text = base64.b64encode(buffer).decode('utf-8')
            annotated_image_base64 = f"data:image/jpeg;base64,{jpg_as_text}"

            # 提取检测结果
            boxes = results[0].boxes
            fire_conf = 0.0
            smoke_conf = 0.0
            has_fire = False
            has_smoke = False

            for box in boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                class_name = detector.model.names[cls_id]
                if class_name == 'fire':
                    if conf > fire_conf:
                        fire_conf = conf
                    has_fire = True
                elif class_name == 'smoke':
                    if conf > smoke_conf:
                        smoke_conf = conf
                    has_smoke = True

            # === 1 分钟去重 + 保存逻辑 ===
            if has_fire or has_smoke:
                now = datetime.now()
                last_time = last_upload_time.get(camera_id)

                if last_time and (now - last_time) < timedelta(minutes=1):
                    print(f"📸 摄像头 {camera_id} 1 分钟内已上传，跳过本次截图")
                else:
                    filename = f"realtime_{camera_id}_{now.strftime('%Y%m%d_%H%M%S')}.jpg"
                    filepath = os.path.join('uploads', 'fire_images', filename)
                    os.makedirs(os.path.dirname(filepath), exist_ok=True)

                    # 👇 关键修复：检查 cv2.imwrite 是否成功
                    print(f"📸 尝试保存火灾截图: {filepath}")
                    if not cv2.imwrite(filepath, annotated_frame[:, :, ::-1]):
                        print(f"❌ 图片保存失败！路径: {filepath}")
                        # 可选：不插入数据库，避免无效记录
                        emit('result', {'warning': '检测到火灾/烟雾，但截图保存失败'})
                    else:
                        print(f"✅ 火灾截图保存成功: {filepath}")
                        host = request.host
                        image_url = f"http://{host}/uploads/fire_images/{filename}"
                        severity = 'high' if has_fire else 'medium'

                        record = FireRecord(
                            image_url=image_url,
                            location=f'摄像头 {camera_id}',
                            severity=severity,
                            occurred_at=now
                        )
                        db.session.add(record)
                        db.session.commit()

                        last_upload_time[camera_id] = now

                        emit('new_fire_record', {
                            'id': record.id,
                            'image_url': image_url,
                            'location': record.location,
                            'severity': record.severity,
                            'occurred_at': record.occurred_at.isoformat()
                        })

            emit('result', {
                'image': annotated_image_base64,
                'fire_detected': has_fire,
                'smoke_detected': has_smoke,
                'fire_confidence': fire_conf,
                'smoke_confidence': smoke_conf,
                'camera_id': camera_id  # 👈 关键！告诉前端这是哪个摄像头的结果
            })

        except Exception as e:
            print("实时检测错误:", str(e))
            emit('result', {'error': str(e)})