from ultralytics import YOLO
import os

def main():
    # 自动使用当前脚本所在目录为项目根目录
    PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_YAML = os.path.join(PROJECT_DIR, 'data.yaml')
    
    # 检查 data.yaml 是否存在
    if not os.path.exists(DATA_YAML):
        raise FileNotFoundError(
            f"❌ 未找到 data.yaml！请确保它在项目根目录。\n"
            f"当前查找路径: {DATA_YAML}"
        )
    
    print("✅ 开始训练 YOLOv8 火灾与烟雾检测模型...")
    print(f"数据配置: {DATA_YAML}")
    print("模型: yolov8n.pt (自动下载)")
    print("设备: CPU (安全模式)")

    # 🔥 直接使用 'yolov8n.pt' —— 首次运行会自动下载
    model = YOLO('yolov8n.pt')

    # 训练配置（CPU 优化）
    model.train(
        data=DATA_YAML,
        epochs=50,                     # 可根据需要调整
        imgsz=640,                     # 输入尺寸
        batch=8,                       # CPU 建议 4~8
        name='fire_smoke_yolov8',      # 实验名称
        project='runs/train',          # 保存到 runs/train/fire_smoke_yolov8/
        device='cpu',                  # 🔥 关键：强制使用 CPU
        save_period=5,                 # 每5轮保存一次
        patience=20,                   # 早停（20轮无提升则停）
        plots=True,                    # 生成训练曲线
        exist_ok=True,                 # 允许覆盖同名实验
        workers=2,                     # 减少数据加载线程（CPU 友好）
    )

    print("🎉 训练完成！")
    print("模型保存路径: runs/train/fire_smoke_yolov8/weights/best.pt")

if __name__ == '__main__':
    main()