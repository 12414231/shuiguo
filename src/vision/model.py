# src/vision/model.py
import torch
import torch.nn as nn
from torchvision.models import efficientnet_b0  # 导入 PyTorch 的 EfficientNet-B0


def load_model(model_path, num_classes=61):
    """
    加载 PyTorch 模型权重。

    Args:
        model_path (str): .pth 文件的路径。
        num_classes (int): 模型的类别数量。

    Returns:
        torch.nn.Module: 加载了权重的模型实例。
    """
    print(f"正在从 {model_path} 加载 PyTorch 模型...")

    # 1. 创建模型实例
    # torchvision 的 efficientnet_b0 默认输出是1000维的，我们需要修改最后一层
    model = efficientnet_b0(pretrained=False)  # 不加载预训练权重

    # 替换最后的全连接层以匹配您的类别数
    # 获取原模型的最后一层输入特征数
    in_features = model.classifier[-1].in_features
    model.classifier[-1] = nn.Linear(in_features, num_classes)

    # 2. 加载权重
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    state_dict = torch.load(model_path, map_location=device)
    model.load_state_dict(state_dict)

    # 3. 设置为评估模式
    model.eval()
    print("PyTorch 模型加载成功。")
    return model