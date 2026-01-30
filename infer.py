# infer.py
from ultralytics import YOLO
import cv2

# 加载从算力云下载的模型
model = YOLO('model/weights/best.pt')  # 自动识别类别（来自模型内部）

# 推理（CPU 模式）
results = model('test_image.jpg', device='cpu', conf=0.25)

# 保存结果图
results[0].save(filename='output.jpg')
print("✅ 检测完成！结果已保存为 output.jpg")

# 打印检测结果
boxes = results[0].boxes
for box in boxes:
    cls = int(box.cls[0])
    conf = float(box.conf[0])
    name = model.names[cls]
    print(f"检测到: {name}, 置信度: {conf:.2f}")