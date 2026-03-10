# streamlit_app/pages/rag_search_page.py
import streamlit as st
from src.retrieval.rag_search import query_knowledge_base_stream

# --- 页面配置 ---
st.set_page_config(page_title="苹果草莓樱桃知识库", page_icon="📖", layout="wide")
st.title("📖 苹果草莓樱桃知识库")
st.subheader("基于本地文档库的智能问答")

user_query = st.text_input("请输入您的农业问题:")

if st.button("获取答案") or user_query:
    if user_query:
        st.write("**您询问:** ", user_query)
        st.write("---")
        st.write("**正在思考中...**")

        # 调用RAG函数获取答案
        st.write("**专家建议:**")
        st.write_stream(query_knowledge_base_stream(user_query))

    else:
        st.warning("请输入一个问题后再点击按钮。")

# --- 添加一个简单的提示 ---
st.markdown("---")
st.caption("💡 提示：本助手基于您上传的文档进行回答。请确保您的问题与文档内容相关。")