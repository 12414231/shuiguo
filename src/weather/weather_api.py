# src/weather/weather_api.py
import os
import requests


def fetch_weather(city_name):
    """
    使用高德地图API获取指定城市的天气信息。

    Args:
        city_name (str): 城市名称。

    Returns:
        dict: 包含天气信息的字典，如果失败则返回 None。
    """
    key = os.getenv("AMAP_API_KEY")  # 从环境变量中读取
    if not key:
        print("错误：未找到 AMAP_API_KEY 环境变量。")
        return None

    # 高德地图天气API URL
    url = "https://restapi.amap.com/v3/weather/weatherInfo"
    params = {
        'key': key,
        'city': city_name,
        'extensions': 'base'  # base: 实况天气；all: 预报天气
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()  # 如果响应状态码不是200，会抛出异常
        data = response.json()

        if data.get('status') == '1':
            # 成功获取数据
            weather_info = data['lives'][0]  # 获取第一个城市的数据
            return {
                'city': weather_info['city'],
                'weather': weather_info['weather'],
                'temperature': float(weather_info['temperature']),
                'wind_direction': weather_info['winddirection'],
                'wind_power': weather_info['windpower'],
                'humidity': int(weather_info['humidity']),
            }
        else:
            print(f"高德API返回错误: {data.get('info')}")
            return None

    except requests.exceptions.RequestException as e:
        print(f"网络请求失败: {e}")
        return None
    except KeyError:
        print("API响应格式异常，缺少预期字段。")
        return None