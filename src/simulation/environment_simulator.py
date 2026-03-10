# src/simulation/environment_simulator.py
import random

class EnvironmentSimulator:
    def __init__(self, initial_temperature=20, initial_humidity=60, initial_co2=400, initial_light=500):
        self.temperature = initial_temperature
        self.humidity = initial_humidity
        self.co2 = initial_co2
        self.light = initial_light

    def update_environment(self):
        """随机更新环境参数"""
        self.temperature += random.uniform(-2, 2)
        self.humidity += random.uniform(-5, 5)
        self.co2 += random.uniform(-20, 20)
        self.light += random.uniform(-50, 50)

    def get_environment_data(self):
        """获取当前环境数据"""
        return {
            'temperature': round(self.temperature, 2),
            'humidity': round(self.humidity, 2),
            'co2': round(self.co2, 2),  # 单位 ppm
            'light': round(self.light, 2) # 单位 lux
        }