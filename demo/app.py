import streamlit as st
import requests
import os

# --- 配置 ---
API_BASE_URL = os.getenv("API_URL", "http://127.0.0.1:8000/api/detect")

# --- 页面 ---
st.set_page_config(page_title="Topprism Vision", layout="wide")
st.title("TOPPRISM - 图片检测系统 (重构版)")

st.info("这是一个基于FastAPI和Streamlit重构的全新版本，实现了前后端分离。")

# --- 主应用 ---
uploaded_file = st.file_uploader("上传一张图片进行分析", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    st.image(uploaded_file, caption="已上传的图片", use_column_width=True)

    st.subheader("选择检测服务")

    # 定义API端点信息
    endpoints = {
        "exif": "EXIF信息检测",
        "shopsign": "门店招牌检测",
        "recapturing": "翻拍检测",
        "tamper": "贴图检测",
        "comprehensive": "综合判断",
        "shop-match": "门店匹配",
    }

    # 创建按钮
    cols = st.columns(4)
    col_idx = 0
    for endpoint, name in endpoints.items():
        if cols[col_idx].button(name, key=endpoint):
            with st.spinner(f"正在调用 {name} 服务..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                try:
                    response = requests.post(f"{API_BASE_URL}/{endpoint}", files=files, timeout=60)
                    response.raise_for_status()  # 如果请求失败则抛出HTTPError
                    
                    st.subheader("API 响应结果:")
                    st.json(response.json())

                except requests.exceptions.RequestException as e:
                    st.error(f"请求API时发生错误: {e}")
        
        col_idx = (col_idx + 1) % 4
