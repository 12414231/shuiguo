# streamlit_app/app.py
import sys
import os

# 将项目根目录添加到模块搜索路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# streamlit_app/app.py
import streamlit as st

# --- 主页配置 ---
st.set_page_config(page_title="果园专家助手", page_icon="🍎", layout="wide")

# --- 主页内容 ---
st.title("🍎 果园专家助手")
st.subheader("为您提供专业的水果种植与管理咨询")

st.markdown("""
### 欢迎使用果园专家助手！

本助手集成了多种功能，帮助您更好地管理果园：

- **📖 农业知识库**: 通过文字提问，获取基于您上传文档的专业解答。
- **🩺 病症诊断**: 上传图片，AI识别果树病害并提供治疗方案。
- **🌤️ 天气查询**:  获取未来天气，指导农事活动。
- **📊 环境监控**:  模拟并分析果园环境数据。

请选择左侧边栏的功能进行体验。
""")

st.markdown("""
### 快速开始

- 点击左侧 **📖 农业知识库**，开始文字问答。
- 点击左侧 **🩺 病症诊断**，上传图片进行诊断。
""")

# --- 添加侧边栏导航 ---
st.sidebar.header("功能导航")
# 修改：路径改为相对于 streamlit_app/ 目录
st.sidebar.page_link("pages/rag_search_page.py", label="📖 农业知识库", icon="📖")
st.sidebar.page_link("pages/disease_page.py", label="🩺 病症诊断", icon="🩺")
st.sidebar.page_link("pages/weather_page.py", label="🌤️ 天气查询", icon="🌤️")
st.sidebar.page_link("pages/environment_page.py", label="📊 环境监控", icon="📊")

st.sidebar.markdown("---")
st.sidebar.info("智能农业，科技兴农 🚜")

# --- 添加一个简单的提示 ---
st.markdown("---")
st.caption("💡 提示：本助手旨在辅助决策，具体操作请结合实际情况。")