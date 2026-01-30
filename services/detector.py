# services/detector.py
from ultralytics import YOLO
from PIL import Image as PILImage
import cv2
from config import MODEL_PATH

class FireSmokeDetector:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            print("正在加载火灾烟雾检测模型...")
            cls._instance.model = YOLO(MODEL_PATH)
            cls._instance.model.to('cpu')
            print("✅ 模型加载成功！")
        return cls._instance

    def detect_image(self, image_path):
        image = PILImage.open(image_path).convert('RGB')
        results = self.model(image, device='cpu', conf=0.3, imgsz=640)
        return results[0]
    
    def detect_image_from_frame(self, frame_rgb):
        """从 RGB numpy array 检测（用于视频帧）"""
        image = PILImage.fromarray(frame_rgb)
        results = self.model(image, device='cpu', conf=0.3, imgsz=640)
        return results[0]

    def annotate_and_save(self, results, original_path):
        annotated_image = results.plot()
        annotated_pil = PILImage.fromarray(cv2.cvtColor(annotated_image, cv2.COLOR_BGR2RGB))
    
        from utils.helpers import generate_timestamp
        timestamp = generate_timestamp()
        annotated_filename = f"annotated_{timestamp}.jpg"
        from config import UPLOAD_FOLDER
        annotated_path = os.path.join(UPLOAD_FOLDER, annotated_filename)
        annotated_pil.save(annotated_path)
        return annotated_path, annotated_filename  # ✅ 返回文件名（用于 URL）