# streamlit_app/pages/environment_page.py
import streamlit as st
import pandas as pd
import numpy as np
import cv2
from src.simulation.environment_simulator import EnvironmentSimulator


def app():
    st.title("📊 环境监控")
    st.subheader("温室内的环境数据与摄像头监控")

    # --- 第一部分：环境数据模拟 ---
    # 初始化模拟器
    if 'simulator' not in st.session_state:
        st.session_state.simulator = EnvironmentSimulator()

    simulator = st.session_state.simulator

    # 刷新数据按钮
    if st.button('🔄 刷新传感器数据'):
        simulator.update_environment()
        st.rerun()  # 刷新页面以显示新数据

    # 获取当前数据
    env_data = simulator.get_environment_data()

    # 创建仪表盘样式的指标
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("🌡️ 温度", f"{env_data['temperature']} °C")
    col2.metric("💧 湿度", f"{env_data['humidity']} %")
    col3.metric("💨 CO₂ 浓度", f"{env_data['co2']} ppm")
    col4.metric("☀️ 光照强度", f"{env_data['light']} lux")

    # 将数据转换为DataFrame，用于绘制图表
    df = pd.DataFrame(list(env_data.items()), columns=['参数', '数值'])

    st.subheader("📈 当前环境参数")
    st.dataframe(df, use_container_width=True)

    st.divider()  # 添加一个分割线

    # --- 第二部分：摄像头监控 ---
    st.subheader("📹 温室摄像头监控")
    st.caption("点击下方按钮启动摄像头并拍照，可查看温室当前状况。")

    # 初始化会话状态，用于控制摄像头的开启和关闭
    if 'camera_on' not in st.session_state:
        st.session_state.camera_on = False

    def toggle_camera():
        """切换摄像头状态的回调函数"""
        st.session_state.camera_on = not st.session_state.camera_on

    # 创建开启/关闭按钮
    if st.session_state.camera_on:
        st.button("❌ 关闭摄像头", on_click=toggle_camera, type="secondary")
    else:
        st.button("📷 开启摄像头", on_click=toggle_camera, type="primary")

    # 根据会话状态决定是否显示摄像头
    if st.session_state.camera_on:
        # 摄像头开启时，显示 camera_input
        picture = st.camera_input("拍摄温室实时画面", key=f"camera_{st.session_state.camera_on}")

        if picture:
            # 将拍摄的照片显示出来
            st.image(picture, caption="监控快照", use_column_width=True)

            # 这里可以添加一个简单的图像分析逻辑
            # 示例：将图像转为numpy数组进行简单分析
            file_bytes = np.asarray(bytearray(picture.read()), dtype=np.uint8)
            image = cv2.imdecode(file_bytes, 1)

            # 示例：检测平均亮度 (BGR -> Gray -> Mean)
            gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            avg_brightness = cv2.mean(gray_image)[0]

            # 基于亮度给出一个非常基础的判断
            if avg_brightness < 50:  # 假设平均亮度低于50认为过暗
                st.warning("⚠️ 分析提示：当前画面较暗，可能需要人工检查照明系统。")
            elif avg_brightness > 200:  # 假设平均亮度高于200认为过亮
                st.warning("⚠️ 分析提示：当前画面过亮，可能需要检查遮光设施。")
            else:
                st.success("✅ 分析提示：画面亮度正常。")
    else:
        # 摄像头关闭时，显示一个占位符或提示
        st.info("摄像头已关闭。点击上方按钮以开启监控。")


if __name__ == "__main__":
    app()