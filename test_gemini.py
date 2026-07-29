from dotenv import load_dotenv
load_dotenv()

from google import genai

client = genai.Client()  # 환경변수 GEMINI_API_KEY를 자동으로 읽음

text = input("질문을 입력하세요: ")

interaction = client.interactions.create(
    model="gemini-3.5-flash",
    input=text
)

print(interaction.output_text)
