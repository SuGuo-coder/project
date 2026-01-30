# services/video_processor.py
import cv2
import subprocess
import os
import tempfile
from services.detector import FireSmokeDetector

def process_video(video_path, output_filename):
    detector = FireSmokeDetector()
    cap = cv2.VideoCapture(video_path)
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    temp_dir = tempfile.mkdtemp()
    frame_paths = []

    max_fire_conf = 0.0
    max_smoke_conf = 0.0
    detected = False

    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = detector.model(frame_rgb, device='cpu', conf=0.3, imgsz=640)
        annotated_frame = results[0].plot()

        frame_path = os.path.join(temp_dir, f"frame_{frame_count:06d}.jpg")
        cv2.imwrite(frame_path, annotated_frame)
        frame_paths.append(frame_path)

        # 提取置信度（略，参考原逻辑）

    cap.release()

    # 合成视频
    output_path = os.path.join(temp_dir, "..", output_filename)
    cmd = [
        'ffmpeg', '-y', '-framerate', str(fps),
        '-i', os.path.join(temp_dir, 'frame_%06d.jpg'),
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', output_path
    ]
    subprocess.run(cmd, check=True)
    return output_path, detected, max_fire_conf, max_smoke_conf