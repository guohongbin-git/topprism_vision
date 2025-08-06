import json
import re
import ast
from typing import Optional

class JSONProcessor:
    @staticmethod
    def extract_llm_content(llm_response):
        try:
            # 处理嵌套的响应结构
            if isinstance(llm_response, dict):
                # 检查是否有json_data字段，这是实际的LLM响应
                actual_response = llm_response.get('json_data', llm_response)
                # 安全获取choices字段
                choices = actual_response.get('choices', [])
                if not choices:
                    return f
                
                # 从实际响应中提取content
                content = actual_response['choices'][0]['message']['content']
            else:
                # 解析字符串类型的响应
                response_dict = ast.literal_eval(llm_response)
                actual_response = response_dict.get('json_data', response_dict)
                content = actual_response['choices'][0]['message']['content']

            return JSONProcessor._extract_json_block(content)
        except (KeyError, IndexError, SyntaxError) as e:
            return f"Error extracting LLM content: {str(e)} | Raw content: {str(llm_response)}"

    @staticmethod
    def _extract_json_block(content: str) -> str:
        # Enhanced JSON block extraction with error handling
        json_match = re.search(r'```json\n(.*?)\n```', content, re.DOTALL)
        if json_match:
            return json_match.group(1)
        # Check for unformatted JSON if no code block found
        if content.strip().startswith('{') and content.strip().endswith('}'):
            return content.strip()
        return content  # Return original content if no JSON found

    @staticmethod
    def extract_json(content: str) -> Optional[dict]:
        if not content or not isinstance(content, str):
            return None
        try:
            # First try ast.literal_eval for Python-style dicts
            return ast.literal_eval(content)
        except (SyntaxError, ValueError) as e:
            # Then try JSON parsing with quote replacement
            try:
                # Replace single quotes to handle malformed JSON
                json_str = content.replace("'", '"')
                return json.loads(json_str)
            except json.JSONDecodeError as je:
                # Log detailed error for debugging
                print(f"JSON parsing failed - Content: {content[:100]} | Error: {str(je)}")
                return None