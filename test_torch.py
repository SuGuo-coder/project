import torch
print("PyTorch 版本:", torch.__version__)
print("是否可用 CUDA:", torch.cuda.is_available())
print("设备:", torch.device("cpu"))