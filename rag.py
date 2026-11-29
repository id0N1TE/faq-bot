from dotenv import load_dotenv
from google import genai
from google.genai import types
from search import search  # search.pyの検索関数を使う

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

while True:
    question = input("質問> ")
    if question == "exit":
        break

    # 1. 検索：質問に近いFAQを3件取ってくる
    hits = search(question, k=3)
    context = "\n\n".join(
        f"[{row['ID']}] Q: {row['質問']}\nA: {row['回答']}" for row, _ in hits
    )

    # 2. 拡張：FAQを質問と一緒にプロンプトに入れる
    prompt = f"【参考FAQ】\n{context}\n\n【お客様の質問】\n{question}"

    # 3. 生成：LLMに答えさせる
    response = client.models.generate_content(model=MODEL, contents=prompt, config=config)
    print(response.text)
    print("（参照FAQ:", ", ".join(row["ID"] for row, _ in hits), "）\n")