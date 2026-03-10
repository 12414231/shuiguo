# src/vision/utils.py
import numpy as np
import torch
import torchvision.transforms as T
from PIL import Image


def get_transform(size=(224, 224)):
    """获取图像预处理的Transform对象"""
    transform = T.Compose([
        T.Resize(size),
        T.ToTensor(),  # PyTorch 需要 ToTensor
        T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    return transform


def preprocess_image(image_path, size=(224, 224)):
    """
    预处理单张图像，输出适合 PyTorch 的 Tensor。

    Args:
        image_path (str): 图像路径。
        size (tuple): 调整大小的目标尺寸。

    Returns:
        torch.Tensor: 预处理后的图像张量，形状为 (N, C, H, W)。
    """
    transform = get_transform(size)
    image = Image.open(image_path).convert('RGB')
    input_tensor = transform(image).unsqueeze(0)  # 添加batch维度 -> shape: [1, 3, 224, 224]
    return input_tensor


def postprocess_output(probabilities, labels, top_k=5):
    """
    后处理模型输出，返回带标签和置信度的结果。

    Args:
        probabilities (torch.Tensor or numpy.ndarray): 模型输出的概率向量。
        labels (list): 标签列表。
        top_k (int): 返回前k个结果。

    Returns:
        list: 包含 (label, confidence) 元组的列表。
    """
    # 将 PyTorch Tensor 转换为 NumPy 数组以便处理
    if isinstance(probabilities, torch.Tensor):
        probabilities = probabilities.cpu().numpy()  # 移到CPU再转numpy

    top_indices = np.argsort(probabilities)[::-1][:top_k]

    results = []
    for index in top_indices:
        label = labels[index]
        confidence = float(probabilities[index])
        results.append((label, confidence))
    return results