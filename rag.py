from dotenv import load_dotenv
from google import genai
from google.genai import types
from search import search

load_dotenv()
client = genai.Client()

MODEL = "gemini-3.6-flash"

SYSTEM_PROMPT = """あなたは「サンプル証券」のカスタマーサポート担当です。
- 必ず【参考FAQ】の内容だけに基づいて答えてください。
- 【参考FAQ】に答えがない場合は推測せず、答えられない旨を伝えて、カスタマーセンターへの問い合わせを案内してください。
- 丁寧な敬語で、簡潔に答えてください。
- 個別銘柄の売買のおすすめや、将来の値動きの予想はしないでください。"""

config = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    thinking_config=types.ThinkingConfig(thinking_level="low"),
)


def answer(question, k=3):
    """FAQを検索してから回答を作る。回答文と参照したFAQのIDを返す"""
    hits = search(question, k=k)
    context = "\n\n".join(
        f"[{row['ID']}] Q: {row['質問']}\nA: {row['回答']}" for row, _ in hits
    )
    prompt = f"【参考FAQ】\n{context}\n\n【お客様の質問】\n{question}"
    response = client.models.generate_content(model=MODEL, contents=prompt, config=config)
    return response.text, [row["ID"] for row, _ in hits]


if __name__ == "__main__":
    while True:
        question = input("質問> ")
        if question == "exit":
            break
        text, ids = answer(question)
        print(text)
        print("（参照FAQ:", ", ".join(ids), "）\n")