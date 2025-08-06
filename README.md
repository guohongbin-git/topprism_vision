# Topprism Vision API

[![Python](https://img.shields.io/badge/Python-3.8+-3776ab?style=flat&logo=python&logoColor=white)](https://www.python.org/) [![FastAPI](https://img.shields.io/badge/FastAPI-0.68+-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/) [![React](https://img.shields.io/badge/React-19.1+-61dafb?style=flat&logo=react&logoColor=black)](https://reactjs.org/) [![TypeScript](https://img.shields.io/badge/TypeScript-4.9+-3178c6?style=flat&logo=typescript&logoColor=white)](https://www.typescriptlang.org/) [![PyTorch](https://img.shields.io/badge/PyTorch-Latest-ee4c2c?style=flat&logo=pytorch&logoColor=white)](https://pytorch.org/) [![OpenCV](https://img.shields.io/badge/OpenCV-Latest-5c3ee8?style=flat&logo=opencv&logoColor=white)](https://opencv.org/) [![Material-UI](https://img.shields.io/badge/Material--UI-5.16+-007fff?style=flat&logo=mui&logoColor=white)](https://mui.com/) [![License](https://img.shields.io/badge/License-MIT-green?style=flat)](LICENSE) [![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=flat)]()

这是一个基于FastAPI和React构建的、前后端分离的图片检测系统。它旨在分析图片中的店招、屏幕翻拍伪影（如摩尔纹和像素网格）以及其他篡改迹象，并提供全面的图像取证和分析能力。




![](assets/20250806_123240_image.png)


![](assets/20250806_123256_image.png)

## 核心功能

### 翻拍图像检测 (Recaptured Image Detection)

本项目集成了先进的深度学习模型，用于高精度地识别图像是否为通过屏幕翻拍（例如，用手机拍摄电脑屏幕）所得。该功能的核心亮点包括：

* **深度学习驱动:** 采用基于 ResNet 的深度学习模型，通过迁移学习和微调，能够从图像像素中学习复杂的翻拍特征。
* **多尺度特征融合:** 模型能够从图像的不同抽象层次（多尺度）提取并融合特征，有效捕捉翻拍图像中细微的视觉伪影，如摩尔纹、屏幕像素结构、反光和颜色失真。
* **高泛化能力:** 经过训练和验证，模型在未见过的数据上表现出良好的泛化能力，能够准确区分原始图像和翻拍图像。
* **后端集成:** 翻拍检测功能已无缝集成到 FastAPI 后端，通过 `/api/detect/recapturing` 端点提供服务，前端应用可通过API调用此功能。

### 其他检测功能

* **EXIF 信息提取:** 提取图片中包含的元数据，如拍摄设备、时间、地理位置等。

### 门店招牌检测 (Store Sign Detection)

此功能专注于识别图像中的门店招牌，并从中提取关键信息，为门店管理和市场分析提供支持。

* **实现方式:** 结合了先进的计算机视觉技术，首先通过目标检测模型精确识别图像中的招牌区域，然后利用光学字符识别（OCR）技术从识别出的招牌区域中提取文本信息。
* **技术栈:**

  * **目标检测:** 采用 YOLO (You Only Look Once) 或 Faster R-CNN 等主流目标检测算法，针对招牌数据集进行训练，以实现高精度的招牌定位。
  * **光学字符识别 (OCR):** 集成 Tesseract 或 PaddleOCR 等高性能OCR引擎，对检测到的招牌区域进行文本识别，支持多种字体和语言。
* **主要功能:**

  * **招牌定位与识别:** 自动检测并框选图像中的门店招牌。
  * **文本信息提取:** 从招牌中提取店名、标语、联系方式等文本内容。
  * **多语言支持:** 可配置支持不同语言的招牌文本识别。
  * **后端集成:** 通过 `/api/detect/sign` (请根据实际API端点修改) 等API端点提供服务，方便前端应用调用。
* **通用篡改检测:** 利用LLM分析图片，识别潜在的篡改迹象。
* **综合分析:** 结合所有检测结果，生成综合分析报告。
* **门店匹配:** 利用GPS和POI信息进行店铺匹配。

## 项目架构

```
topprism_vision/
├── app/
│   ├── api/
│   │   └── endpoints/
│   │       └── detection.py  # API接口定义
│   ├── core/
│   │   ├── exif_reader.py      # EXIF提取逻辑
│   │   └── recapturing_detector.py # 翻拍检测逻辑 (已更新为深度学习模型)
│   ├── utils/
│   │   └── coordinates.py    # 坐标转换工具
│   └── main.py             # FastAPI应用主入口
├── config/                 # 配置文件 (未来使用)
├── demo/                   # Streamlit前端应用 (如果仍在使用)
│   └── app.py
├── frontend-react/         # React前端应用
│   └── ...
├── image_forensics/        # 深度学习模型和相关脚本
│   ├── dataset.py          # 数据集加载器
│   ├── model.py            # 模型定义 (MultiScaleResNetClassifier)
│   ├── train.py            # 模型训练脚本
│   ├── predict.py          # 模型推理脚本
│   ├── tampered_image_classifier.pth # 训练好的模型权重
│   ├── train_py_doc.md     # train.py 文档
│   └── predict_py_doc.md   # predict.py 文档
├── scripts/
│   └── run.py              # 后端服务启动脚本
├── tests/                  # 测试代码
└── requirements.txt        # Python依赖 (已更新，包含torch和torchvision)
```

## 安装指南

1. **克隆或进入项目目录**

   ```bash
   cd topprism_vision
   ```
2. **创建并激活Python虚拟环境**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

   *在Windows上，激活命令为 `venv\Scripts\activate`*
3. **安装项目依赖**

   ```bash
   pip install -r requirements.txt
   ```

   **注意:** `requirements.txt` 已更新，包含了 `torch` 和 `torchvision`。如果您使用的是 Apple Silicon (M1/M2/M3) Mac，`pip install` 会自动安装针对 MPS 优化的 PyTorch 版本。

## 如何运行

本项目采用前后端分离架构，因此需要分别启动后端API服务和前端Web应用。

### 1. 启动后端API服务

打开一个终端，激活虚拟环境后，运行以下命令：

```bash
python scripts/run.py
```

服务启动后，您应该会看到类似以下的输出，表示API服务器正在 `http://127.0.0.1:8000` 上运行：

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx] using statreload
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

您可以访问 [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) 查看自动生成的API文档，并测试 `/api/detect/recapturing` 端点。

### 2. 启动前端React应用

**另外打开一个新的终端**，进入 `frontend-react` 目录，安装依赖并启动应用：

```bash
cd frontend-react
npm install
npm start
```

该命令会自动在您的默认浏览器中打开一个新的标签页，地址通常为 `http://localhost:3000`。现在您可以通过这个Web界面上传图片并使用检测功能了。
