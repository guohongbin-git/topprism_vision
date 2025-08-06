import torch
import torch.nn as nn
from torchvision import models

def get_recapturing_model(pretrained: bool = True) -> nn.Module:
    """
    构建并返回一个用于翻拍检测的、基于ResNet-18的PyTorch模型。

    :param pretrained: 是否加载在ImageNet上预训练的权重。
    :return: 一个PyTorch模型实例。
    """
    # 加载预训练的ResNet-18模型
    model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1 if pretrained else None)

    # 冻结模型的所有参数，因为它们已经包含了很好的通用特征
    for param in model.parameters():
        param.requires_grad = False

    # 获取模型最后一个全连接层(fc)的输入特征数
    num_ftrs = model.fc.in_features

    # 将原始的全连接层替换为一个新的、为我们任务定制的层。
    # 这个新层是唯一一个需要训练(微调)的部分。
    # 输出维度为2，分别对应 "正常" 和 "翻拍" 两个类别。
    model.fc = nn.Sequential(
        nn.Linear(num_ftrs, 256),
        nn.ReLU(),
        nn.Dropout(0.5),
        nn.Linear(256, 2)
    )
    
    # 确保我们新加的层的参数是可训练的
    for param in model.fc.parameters():
        param.requires_grad = True

    return model

if __name__ == '__main__':
    # 用于测试模型结构是否正确的简单脚本
    model = get_recapturing_model()
    print(model)
    
    # 创建一个假的输入张量来测试前向传播
    dummy_input = torch.randn(1, 3, 224, 224)
    output = model(dummy_input)
    print(f"\nDummy input shape: {dummy_input.shape}")
    print(f"Output shape: {output.shape}")
    print(f"Output: {output}")
