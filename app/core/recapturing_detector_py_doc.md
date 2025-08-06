### `recapturing_detector.py` 文档

**文件路径:** `/Users/guohongbin/projects/kangkong1.0/topprism_vision/app/core/recapturing_detector.py`

**功能概述:**
`recapturing_detector.py` 文件定义了 `RecapturingDetector` 类，该类负责使用预训练的深度学习模型来检测图像是否为屏幕翻拍。它作为后端 API 的核心组件，接收图像字节流，并返回翻拍检测结果。

**主要类:**

#### `RecapturingDetector`

*   **功能:** 封装了翻拍检测的深度学习模型加载和推理逻辑。
*   **类变量 (单例模式加载模型):**
    *   `_model`: 存储加载的 `MultiScaleResNetClassifier` 模型实例。模型只会在第一次实例化 `RecapturingDetector` 时加载一次。
    *   `_device`: 存储 PyTorch 设备（MPS 或 CPU）。
    *   `_preprocess`: 存储图像预处理的 `torchvision.transforms` 管道。

*   **`__init__(self, image_bytes: bytes)`**
    *   **功能:** 初始化检测器。如果模型尚未加载，则会加载模型并设置预处理管道。
    *   **参数:**
        *   `image_bytes` (bytes): 输入图像的字节流。
    *   **异常:**
        *   `RuntimeError`: 如果模型加载失败。
        *   `ValueError`: 如果图像字节流无法解码。

*   **`analyze(self) -> dict`**
    *   **功能:** 执行基于深度学习模型的翻拍检测分析。
    *   **返回:**
        *   `dict`: 包含检测结果的字典，例如：
            ```json
            {
                "recaptured": true/false,  // 是否为翻拍
                "confidence": float,       // 预测置信度 (0.0-1.0)
                "reason": str,             // 检测结果的简要说明
                "details": {               // 详细信息
                    "prediction_probability": float // 预测概率
                }
            }
            ```
    *   **异常:**
        *   `RuntimeError`: 如果模型或预处理管道未初始化。
        *   `Exception`: 在分析过程中发生其他错误。

**依赖模块:**

*   `torch`, `torch.nn`, `torchvision.transforms`, `PIL.Image`, `numpy`, `logging`, `os`, `io`
*   `image_forensics.model.MultiScaleResNetClassifier`: 翻拍检测的深度学习模型。

**集成说明:**

该类被 FastAPI 后端（例如 `app/api/endpoints/detection.py` 中的 `/api/detect/recapturing` 端点）调用，以处理图像上传并进行翻拍检测。模型权重 (`tampered_image_classifier.pth`) 预计位于 `topprism_vision/image_forensics/` 目录下。
