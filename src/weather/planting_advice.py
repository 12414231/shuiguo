# src/weather/planting_advice.py
def get_planting_advice(weather_description, temperature):
    """
    根据天气描述和温度给出种植建议。

    Args:
        weather_description (str): 天气描述。
        temperature (float): 温度。

    Returns:
        str: 种植建议。
    """
    advice = f"当前室外温度约为 {temperature}°C。"

    if temperature > 30:
        advice += "气温偏高，需注意灌溉和遮阴，可考虑种植喜热作物。"
    elif temperature < 15:
        advice += "气温偏低，注意保温，可选择耐寒作物或推迟播种。"
    else:
        advice += "气温适宜，是进行多种农事活动的好时机。"

    if '雨' in weather_description or '雪' in weather_description:
        advice += "预计有降水，注意田间排水，防止作物根部积水。"
    elif '晴' in weather_description:
        advice += "天气晴朗，光照充足，需注意及时补水，防止干旱。"
    elif '雾' in weather_description or '霾' in weather_description:
        advice += "能见度较低，光照不足，注意通风和病虫害防治。"

    return advice