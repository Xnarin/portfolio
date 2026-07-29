from dotenv import load_dotenv
load_dotenv()

import json

from flask import Flask, request, jsonify, send_from_directory
from google import genai
from lunar_python import Solar

app = Flask(__name__)
client = genai.Client()

# 한자 천간/지지 -> 한글 독음
GAN_KO = {
    "甲": "갑", "乙": "을", "丙": "병", "丁": "정", "戊": "무",
    "己": "기", "庚": "경", "辛": "신", "壬": "임", "癸": "계",
}
ZHI_KO = {
    "子": "자", "丑": "축", "寅": "인", "卯": "묘", "辰": "진", "巳": "사",
    "午": "오", "未": "미", "申": "신", "酉": "유", "戌": "술", "亥": "해",
}


def to_korean(ganzhi: str) -> str:
    """'甲子' 같은 간지 문자열을 '갑자(甲子)' 형태로 변환"""
    gan, zhi = ganzhi[0], ganzhi[1]
    return f"{GAN_KO[gan]}{ZHI_KO[zhi]}({ganzhi})"


def calculate_saju(birth_date: str, birth_time: str | None):
    """생년월일시로 사주팔자(년/월/일/시주)를 계산"""
    year, month, day = (int(x) for x in birth_date.split("-"))

    if birth_time:
        hour, minute = (int(x) for x in birth_time.split(":"))
    else:
        # 시간 정보가 없으면 시주는 계산하지 않고 정오로 대체
        hour, minute = 12, 0

    solar = Solar.fromYmdHms(year, month, day, hour, minute, 0)
    lunar = solar.getLunar()
    eight_char = lunar.getEightChar()

    return {
        "year": to_korean(eight_char.getYear()),
        "month": to_korean(eight_char.getMonth()),
        "day": to_korean(eight_char.getDay()),
        "time": to_korean(eight_char.getTime()) if birth_time else None,
    }


@app.route("/")
def index():
    return send_from_directory(".", "saju.html")


@app.route("/neodgm.woff2")
def font():
    return send_from_directory(".", "neodgm.woff2")


@app.route("/api/saju", methods=["POST"])
def saju():
    data = request.get_json()
    birth_date = data.get("birth_date")   # 예: "1998-03-15"
    birth_time = data.get("birth_time")   # 예: "14:30" (선택)
    gender = data.get("gender")           # 예: "male" / "female"

    pillars = calculate_saju(birth_date, birth_time)
    gender_ko = "남자" if gender == "male" else "여자"

    pillar_lines = [
        f"년주: {pillars['year']}",
        f"월주: {pillars['month']}",
        f"일주: {pillars['day']} (일간이 본인을 상징)",
    ]
    if pillars["time"]:
        pillar_lines.append(f"시주: {pillars['time']}")
    else:
        pillar_lines.append("시주: 태어난 시간 정보 없음 (시주는 생략)")

    prompt = f"""아래는 정확하게 계산된 사주팔자야. 이 사주를 판타지 세계관으로 번역해서,
이 사람이 판타지 세계에 태어났다면 어떤 존재이고 어떤 역할을 맡게 될지 캐릭터 설정을 만들어줘.

성별: {gender_ko}
{chr(10).join(pillar_lines)}

사주의 일간(본인을 상징하는 기운)과 오행의 강약을 종족, 속성, 클래스, 약점으로 자연스럽게 변형해서 녹여내줘.

반드시 아래 JSON 형식만 출력해. 코드블록이나 다른 설명은 절대 붙이지 마.
{{
  "class_name": "판타지 클래스명 (예: 심연의 물결술사). 8자 이내",
  "race": "종족 (예: 덩굴 정령족). 10자 이내",
  "element": "주 속성 (예: 물). 5자 이내",
  "title": "이 캐릭터를 한 줄로 표현하는 칭호. 20자 이내",
  "summary": "세계관 속에서 이 존재가 어떤 위치이고 어떤 역할을 맡는지 2~3문장 설명",
  "stats": {{
    "지혜": 1~100 사이 정수,
    "생명력": 1~100 사이 정수,
    "직관": 1~100 사이 정수,
    "의지": 1~100 사이 정수,
    "매력": 1~100 사이 정수
  }},
  "skills": [
    {{"name": "고유 스킬명", "desc": "스킬 설명 한 문장"}},
    {{"name": "고유 스킬명", "desc": "스킬 설명 한 문장"}},
    {{"name": "고유 스킬명", "desc": "스킬 설명 한 문장"}}
  ],
  "strength": "이 캐릭터의 강점 한 문장",
  "weakness": "이 캐릭터의 약점 한 문장",
  "party_role": "파티에서 맡는 역할 한 문장 (예: 후방에서 아군을 지키는 서포터)"
}}"""

    interaction = client.interactions.create(
        model="gemini-3.5-flash",
        input=prompt
    )

    raw = interaction.output_text.strip()

    # 혹시 코드블록으로 감싸서 오는 경우 제거
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    try:
        character = json.loads(raw)
    except json.JSONDecodeError:
        return jsonify({"error": "결과를 해석하지 못했어요. 다시 시도해 주세요."}), 502

    return jsonify({"character": character, "pillars": pillars})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
