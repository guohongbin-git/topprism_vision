### `predict.py` 文档

**文件路径:** `/Users/guohongbin/projects/kangkong1.0/topprism_vision/image_forensics/predict.py`

**功能概述:**
`predict.py` 脚本用于加载预训练的深度学习模型，并对新的图像进行翻拍检测（推理）。它提供了一个函数，可以接受图像路径，并返回该图像是否为翻拍以及对应的置信度。

**主要函数:**

#### `predict_image(image_path, model_path, backbone='resnet18')`

*   **功能:** 加载训练好的模型，并对指定图像进行翻拍检测。
*   **参数:**
    *   `image_path` (str): 待检测图像的绝对路径。
    *   `model_path` (str): 训练好的模型权重 (`.pth` 文件) 的绝对路径。
    *   `backbone` (str, optional): 模型骨干网络的名称，应与训练时使用的骨干网络一致。默认为 'resnet18'。
*   **返回:**
    *   `tuple`: 如果成功，返回一个元组 `(prediction_label, probability)`，其中 `prediction_label` 是字符串（"翻拍 (Recaptured)" 或 "非翻拍 (Original)"），`probability` 是预测的概率（0.0 到 1.0）。
    *   `None`: 如果图像加载或处理失败，返回 `None`。
*   **内部流程:**
    1.  **设备配置:** 自动检测并使用 MPS (Apple Silicon GPU) 或 CPU。
    2.  **模型加载:** 加载 `MultiScaleResNetClassifier` 模型，并加载指定的模型权重。
    3.  **图像预处理:** 对输入图像进行与训练时相同的预处理（缩放、转换为 Tensor、归一化），但不包括数据增强。
    4.  **预测:** 使用加载的模型进行前向传播，并通过 Sigmoid 激活函数获取预测概率。
    5.  **结果解释:** 根据概率值（阈值 0.5）判断图像是“翻拍”还是“非翻拍”。

**如何运行:**

1.  确保您已安装所有必要的 Python 库（`torch`, `torchvision`, `Pillow`）。
2.  确保 `model.py` 文件与 `predict.py` 在同一目录下。
3.  在 `if __name__ == '__main__':` 块中，将 `model_path` 和示例图像路径替换为您的实际路径。
4.  在终端中导航到 `image_forensics` 目录：
    ```bash
    cd /Users/guohongbin/projects/kangkong1.0/topprism_vision/image_forensics/
    ```
5.  运行脚本：
    ```bash
    python3 predict.py
    ```
    脚本将对示例图像进行预测并打印结果。

**依赖模块:**

*   `model.py`: 提供 `MultiScaleResNetClassifier` 类，定义了模型架构。
