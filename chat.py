from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()  # .envからAPIキーを読み込む
client = genai.Client()

MODEL = "gemini-3.6-flash"

SYSTEM_PROMPT = """あなたは証券会社のカスタマーサポート担当です。
- 丁寧な敬語で、3文以内で簡潔に答えてください。
- 個別銘柄の売買のおすすめや、将来の値動きの予想はしないでください。
- わからないことは推測せず「お問い合わせ窓口にご確認ください」と答えてください。"""

config = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,  # AIへの役割・ルール
    thinking_config=types.ThinkingConfig(thinking_level="low"),  # 考える量を減らして速くする
)

while True:
    question = input("質問> ")
    if question == "exit":
        break
    response = client.models.generate_content(
        model=MODEL, contents=question, config=config
    )
    print(response.text)