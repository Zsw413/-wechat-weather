import requests
import json
import os
import random
from datetime import datetime

# 从GitHub Secrets读取密钥
APPID = os.environ["WECHAT_APPID"]
APPSECRET = os.environ["WECHAT_APPSECRET"]
OPENID = os.environ["WECHAT_OPENID"]
TEMPLATE_ID = os.environ["WECHAT_TEMPLATE_ID"]
QWEATHER_KEY = os.environ["QWEATHER_KEY"]
CITY = os.environ["CITY"]

# 早安问候语库，可自行增删修改
greeting_list = [
    "早安，新的一天也要闪闪发光",
    "早上好呀，今天也要开心度过",
    "醒啦？美好的一天开始咯",
    "早安，愿你今日诸事顺遂",
    "早上好，记得吃早餐哦"
]

# 每日鼓励语库，可自行增删修改
encouragement_list = [
    "慢慢来，你想要的都在路上",
    "今天的努力，都是未来的铺垫",
    "保持热爱，奔赴山海",
    "你比自己想象中更厉害",
    "认真生活的人，总会有惊喜",
    "不必焦虑，你有自己的节奏",
    "今天也要加油呀，你超棒的"
]

# 1. 获取微信access_token
def get_access_token():
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={APPID}&secret={APPSECRET}"
    res = requests.get(url).json()
    return res["access_token"]

# 2. 获取实时天气
def get_weather():
    # 查询城市ID
    geo_url = f"https://geoapi.qweather.com/v2/city/lookup?location={CITY}&key={QWEATHER_KEY}"
    geo_res = requests.get(geo_url).json()
    location_id = geo_res["location"][0]["id"]
    
    # 获取当日天气
    weather_url = f"https://devapi.qweather.com/v7/weather/now?location={location_id}&key={QWEATHER_KEY}"
    weather_res = requests.get(weather_url).json()
    now = weather_res["now"]
    return {
        "weather": now["text"],
        "temperature": f"{now['temp']}℃",
        "wind": f"{now['windDir']} {now['windScale']}级"
    }

# 3. 发送模板消息
def send_message():
    access_token = get_access_token()
    weather = get_weather()
    today = datetime.now().strftime("%Y年%m月%d日 %A")
    
    # 每天随机选一句问候和鼓励
    greeting = random.choice(greeting_list)
    encouragement = random.choice(encouragement_list)
    
    data = {
        "touser": OPENID,
        "template_id": TEMPLATE_ID,
        "data": {
            "date": {"value": today, "color": "#173177"},
            "city": {"value": CITY, "color": "#173177"},
            "weather": {"value": weather["weather"], "color": "#173177"},
            "temperature": {"value": weather["temperature"], "color": "#FF4D4F"},
            "wind": {"value": weather["wind"], "color": "#173177"},
            "greeting": {"value": greeting, "color": "#FF69B4"},
            "encouragement": {"value": encouragement, "color": "#52C41A"}
        }
    }
    
    url = f"https://api.weixin.qq.com/cgi-bin/message/template/send?access_token={access_token}"
    res = requests.post(url, data=json.dumps(data)).json()
    if res["errcode"] == 0:
        print("推送成功")
    else:
        print(f"推送失败：{res}")

if __name__ == "__main__":
    send_message()
