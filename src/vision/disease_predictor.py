# src/vision/disease_predictor.py
import torch
import torch.nn.functional as F
from .model import load_model
from .utils import preprocess_image, postprocess_output
from .disease_labels import get_all_display_labels


class DiseasePredictor:
    def __init__(self, model_path, num_classes=61):
        """
        初始化疾病预测器。

        Args:
            model_path (str): PyTorch 模型权重文件 (.pth) 的路径。
            num_classes (int): 模型的类别数量。
        """
        # 加载 PyTorch 模型
        self.model = load_model(model_path, num_classes)

        # 加载标签
        self.labels = get_all_display_labels()
        assert len(self.labels) == num_classes, f"标签数量({len(self.labels)})与模型类别数({num_classes})不匹配！"

    def predict(self, image_path):
        """
        对单张图像进行预测。

        Args:
            image_path (str): 输入图像的路径。

        Returns:
            list: 包含 (label, confidence) 元组的列表，按置信度降序排列。
        """
        # 1. 预处理图像
        input_tensor = preprocess_image(image_path)

        # 2. 运行 PyTorch 模型推理
        with torch.no_grad():  # 关闭梯度计算以节省内存和加速
            raw_output = self.model(input_tensor)

            # 3. 获取输出概率
        # 对输出应用 softmax 以获得概率分布
        probabilities = F.softmax(raw_output, dim=1)[0]  # 取第一个批次的输出

        # 4. 后处理输出
        return postprocess_output(probabilities, self.labels, top_k=5)