from dotenv import load_dotenv
from google import genai

load_dotenv()  # .envからAPIキーを読み込む
client = genai.Client()

MODEL = "gemini-3.5-flash"

while True:
    question = input("質問> ")
    if question == "exit":
        break
    response = client.models.generate_content(model=MODEL, contents=question)
    print(response.text)