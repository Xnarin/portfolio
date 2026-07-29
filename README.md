# 사주 판타지 캐릭터

생년월일시로 사주팔자를 계산하고, Gemini API로 그 사주를 판타지 세계관의 캐릭터 설정으로 변환해주는 로컬 웹 앱입니다.

## 기능

- 생년월일 · 시간 · 성별 입력
- `lunar_python`으로 사주팔자(년주 / 월주 / 일주 / 시주) 계산
- Gemini가 사주를 판타지 캐릭터로 변환 — 클래스, 종족, 속성, 스탯, 고유 스킬, 강점/약점, 파티 역할
- 네오둥근모 픽셀 폰트를 쓴 레트로 RPG 스타일 UI

## 실행 방법

1. 의존성 설치

```bash
pip install -r requirements.txt
```

2. `.env.example`을 복사해 `.env`를 만들고 [Google AI Studio](https://aistudio.google.com/apikey)에서 발급받은 키를 넣습니다.

```
GEMINI_API_KEY=your_api_key_here
```

3. 서버 실행

```bash
python server.py
```

4. 브라우저에서 http://127.0.0.1:5000 접속

> `saju.html`을 파일로 직접 열면 API 호출이 동작하지 않습니다. 반드시 서버를 통해 접속하세요.

## 구성

| 파일 | 설명 |
| --- | --- |
| `server.py` | Flask 서버 — 사주 계산 및 Gemini API 호출 |
| `saju.html` | 프론트엔드 (단일 파일) |
| `neodgm.woff2` | 네오둥근모 픽셀 폰트 |
| `test_gemini.py` | Gemini API 동작 확인용 스크립트 |
