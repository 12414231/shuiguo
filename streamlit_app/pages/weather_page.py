# streamlit_app/pages/weather_page.py
import streamlit as st
from src.weather.weather_api import fetch_weather
from src.weather.planting_advice import get_planting_advice


def app():
    st.title("🌤️ 天气查询")
    st.subheader("获取当前天气信息并获得种植建议")

    city = st.text_input("请输入查询的城市:", value="北京")
    if st.button('🔍 查询天气'):
        with st.spinner('正在获取天气数据...'):
            weather_data = fetch_weather(city)
            if weather_data:
                st.success(f"成功获取 {weather_data['city']} 的天气信息！")

                col1, col2 = st.columns(2)
                with col1:
                    st.metric(label="温度", value=f"{weather_data['temperature']} °C")
                    st.metric(label="湿度", value=f"{weather_data['humidity']} %")
                with col2:
                    st.metric(label="天气", value=weather_data['weather'])
                    st.metric(label="风力", value=f"{weather_data['wind_power']} 级")

                planting_advice = get_planting_advice(
                    weather_data['weather'],
                    weather_data['temperature']
                )
                st.subheader("🌱 种植建议:")
                st.info(planting_advice)
            else:
                st.error("无法获取天气数据，请检查城市名称或稍后再试。")


if __name__ == "__main__":
    app()