# /Users/guohongbin/projects/康控1.0/src/utils/llm_client.py
import base64
import httpx
import json
from config.settings import LLM_CONFIG
from typing import Dict, Optional, List
import logging
import asyncio

logger = logging.getLogger(__name__)

class LLMClient:
    def __init__(self, base_url, model_name, timeout=30, max_retries=3):
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"LLM_CONFIG原始值: {LLM_CONFIG}")
        self.logger.info(f"构造函数传入的base_url: {base_url}")
        
        self.base_url = base_url
        self.model_name = model_name
        self.timeout = timeout
        
        self.logger.info(f"最终使用的LLM基础URL: {self.base_url}")
        self.logger.info(f"最终使用的LLM超时时间: {self.timeout}秒")
        self.logger.info(f"完整API地址: {self.base_url}/v1/chat/completions")
        
        self.headers = {
            "Content-Type": "application/json"
        }
        
        self.client = httpx.AsyncClient(timeout=httpx.Timeout(self.timeout, connect=self.timeout, read=self.timeout, write=self.timeout))

    def encode_image(self, image_path: str) -> str:
        """将图像转换为base64编码"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")

    async def analyze_images(self, image_paths: List[str], prompt: str) -> Optional[str]:
        """发送多张图像和提示词到LLM进行分析"""
        content = [{'type': 'text', 'text': prompt}]
        
        for image_path in image_paths:
            base64_image = self.encode_image(image_path)
            content.append({
                'type': 'image_url',
                'image_url': {'url': f'data:image/jpeg;base64,{base64_image}'}
            })

        payload = {
            'model': self.model_name,
            'messages': [
                {
                    'role': 'system',
                    'content': '请使用中文回答所有问题，包括分析结果和推理过程。'
                },
                {
                    'role': 'user',
                    'content': content
                }
            ],
            'max_tokens': 1024
        }

        try:
            response = await self.client.post(
                f'{self.base_url}/v1/chat/completions',
                headers=self.headers,
                json=payload,
            )
            response.raise_for_status()
            response_data = response.json()
            self.logger.info(f'LLM原始响应: {json.dumps(response_data, ensure_ascii=False, indent=2)}')
            
            # 提取并返回message content
            if response_data.get("choices") and len(response_data["choices"]) > 0 and response_data["choices"][0].get("message"):
                content = response_data["choices"][0]["message"].get("content")
                if content:
                    return content.strip()
                else:
                    self.logger.warning("LLM响应中的message content为空")
                    return None
            else:
                self.logger.error(f"LLM响应中未找到有效的choices或message。完整响应: {response_data}")
                return None
        except httpx.RequestError as e:
            self.logger.error(f"LLM请求失败(RequestError): {e}, URL: {e.request.url}")
            return None
        except httpx.HTTPStatusError as e:
            self.logger.error(f"LLM请求返回HTTP错误状态: {e.response.status_code}, 响应: {e.response.text}")
            return None
        except json.JSONDecodeError as e:
            self.logger.error(f"解析LLM响应JSON失败: {e}. 原始文本: '{response.text}'")
            return None
        except Exception as e:
            self.logger.error(f'处理LLM响应时发生未知错误: {e}', exc_info=True)
            return None

    async def close(self):
        await self.client.aclose()

# 添加LLMClient实例化
# Replace the line where llm_client is initialized
llm_client = LLMClient(
    base_url=LLM_CONFIG['base_url'],
    model_name=LLM_CONFIG['model_name'],
    timeout=LLM_CONFIG.get('timeout', 30),
    max_retries=LLM_CONFIG.get('max_retries', 3)
)
