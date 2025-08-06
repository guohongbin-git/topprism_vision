### `train.py` 文档

**文件路径:** `/Users/guohongbin/projects/kangkong1.0/topprism_vision/image_forensics/train.py`

**功能概述:**
`train.py` 脚本负责训练一个深度学习模型，用于区分翻拍图像（Tampered Images）和原始图像（Original Images）。它利用 PyTorch 框架，实现了数据加载、模型定义、训练循环、验证以及模型保存等功能。

**主要函数:**

#### `train_model(tampered_dir, original_dir, num_epochs=10, batch_size=32, learning_rate=0.001, backbone='resnet18', validation_split=0.2, save_path=None)`

*   **功能:** 训练一个图像分类模型。
*   **参数:**
    *   `tampered_dir` (str): 包含翻拍图像的目录的绝对路径。
    *   `original_dir` (str): 包含原始图像的目录的绝对路径。
    *   `num_epochs` (int, optional): 训练的总轮数。默认为 10。
    *   `batch_size` (int, optional): 训练和验证时使用的批次大小。默认为 32。
    *   `learning_rate` (float, optional): 优化器的学习率。默认为 0.001。
    *   `backbone` (str, optional): 用于模型骨干网络的预训练模型名称（例如 'resnet18' 或 'resnet50'）。默认为 'resnet18'。
    *   `validation_split` (float, optional): 用于验证集的数据比例。默认为 0.2 (20%)。
    *   `save_path` (str, optional): 训练完成后模型权重保存的绝对路径。如果为 `None`，则不保存模型。默认为 `None`。
*   **内部流程:**
    1.  **设备配置:** 自动检测并使用 MPS (Apple Silicon GPU) 或 CPU 进行训练。
    2.  **数据转换:** 定义图像预处理和数据增强的转换管道（包括缩放、随机翻转、旋转、颜色抖动、转换为 Tensor 和归一化）。
    3.  **数据集和数据加载器:** 使用 `TamperedImageDataset` 加载图像，并将其划分为训练集和验证集。创建 `DataLoader` 以批量加载数据。
    4.  **模型初始化:** 初始化 `MultiScaleResNetClassifier` 模型，并加载预训练权重。
    5.  **损失函数和优化器:** 使用 `BCEWithLogitsLoss` 作为损失函数，`Adam` 作为优化器。
    6.  **训练循环:** 遍历指定轮数，在训练集上进行前向传播、计算损失、反向传播和参数更新。
    7.  **验证阶段:** 每个 epoch 结束后，在验证集上评估模型的损失和准确率，以监控模型的泛化能力。
    8.  **模型保存:** 如果提供了 `save_path`，则在训练结束后保存模型的 `state_dict`。

**如何运行:**

1.  确保您已安装所有必要的 Python 库（`torch`, `torchvision`, `Pillow`）。
2.  确保 `dataset.py` 和 `model.py` 文件与 `train.py` 在同一目录下。
3.  在终端中导航到 `image_forensics` 目录：
    ```bash
    cd /Users/guohongbin/projects/kangkong1.0/topprism_vision/image_forensics/
    ```
4.  运行脚本：
    ```bash
    python3 train.py
    ```
    脚本将使用 `if __name__ == '__main__':` 块中定义的默认参数（包括数据集路径和模型保存路径）开始训练。

**依赖模块:**

*   `dataset.py`: 提供 `TamperedImageDataset` 类，用于加载和预处理图像数据。
*   `model.py`: 提供 `MultiScaleResNetClassifier` 类，定义了多尺度特征融合的 ResNet 模型架构。
