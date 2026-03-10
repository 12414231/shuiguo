# streamlit_app/pages/disease_page.py
import streamlit as st
from src.vision.disease_predictor import DiseasePredictor
from PIL import Image

# --- 配置 ---
# 指向您新的 .pth 文件
MODEL_PATH = r"D:\tools\Models\nong_chan_bingzheng_shibie\best_efficientnet_b0.pth"
NUM_CLASSES = 61  # 模型类别数


def app():
    st.title("🪴 农作物病害识别")

    # 加载模型和标签
    @st.cache_resource
    def load_disease_model():
        return DiseasePredictor(model_path=MODEL_PATH, num_classes=NUM_CLASSES)

    model = load_disease_model()

    uploaded_file = st.file_uploader("请选择一张病害图片", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        col1, col2 = st.columns(2)
        with col1:
            # 使用 width='stretch' 让 Streamlit 自动调整图像大小以适应列宽
            st.image(image, caption='待检测的图片', width='stretch')
        with col2:
            with st.spinner('正在分析...'):
                predictions = model.predict(uploaded_file)

            st.subheader("识别结果")
            for i, (label, conf) in enumerate(predictions):
                # conf 现在已经是 0.0 - 1.0 之间的概率值
                # 计算用于显示的百分比
                percentage = conf * 100

                # 显示标签和置信度
                st.write(f"**{label}**")

                # conf 可以直接用于 st.progress
                st.progress(conf)

                # 显示百分比置信度
                st.caption(f"置信度: {percentage:.2f}%")
                if i == 2:  # 只显示前3个结果
                    break


if __name__ == "__main__":
    app()