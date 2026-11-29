import time
import pandas as pd
from pydantic import BaseModel
from google.genai import types
from rag import answer, client, MODEL


class Judgement(BaseModel):  # 採点結果の形を決めておく
    verdict: str  # ○ / △ / ×
    reason: str


judge_config = types.GenerateContentConfig(
    response_mime_type="application/json",  # 決まった形で返させる
    response_schema=Judgement,
    thinking_config=types.ThinkingConfig(thinking_level="low"),
)

JUDGE_PROMPT = """あなたは、証券会社のFAQチャットボットの回答を採点する担当者です。
回答が「期待される回答のポイント」を満たしているか判定してください。
- ○：ポイントをすべて満たしている
- △：一部だけ満たしている
- ×：間違っている、またはポイントに反している

【質問】
{question}

【期待される回答のポイント】
{point}

【チャットボットの回答】
{answer}"""

tests = pd.read_excel("data/test_cases.xlsx", sheet_name="テストケース")
results = []

for _, t in tests.iterrows():
    print(f"{t['ID']} を評価中...")
    text, ids = answer(t["質問"])

    # 検索の評価：正解のFAQが参照FAQに入っているか
    expected = [x.strip() for x in str(t["正解のFAQ ID"]).split(",")]
    if expected == ["なし"]:
        search_ok = "-"
    else:
        search_ok = "○" if all(e in ids for e in expected) else "×"

    # 回答の評価：LLMに採点させる（LLM-as-a-Judge）
    judge = client.models.generate_content(
        model=MODEL,
        contents=JUDGE_PROMPT.format(
            question=t["質問"], point=t["期待される回答のポイント"], answer=text
        ),
        config=judge_config,
    ).parsed

    results.append({
        "ID": t["ID"], "質問": t["質問"], "種類": t["種類"],
        "正解FAQ": t["正解のFAQ ID"], "参照FAQ": ", ".join(ids), "検索": search_ok,
        "回答": text, "判定": judge.verdict, "理由": judge.reason,
    })
    time.sleep(10)  # 無料枠の回数制限に引っかからないように待つ

df = pd.DataFrame(results)
df.to_excel("data/eval_result.xlsx", index=False)

print("\n=== 結果 ===")
print("回答の判定:", df["判定"].value_counts().to_dict())
print("検索の成功:", df["検索"].value_counts().to_dict())
print(df[df["判定"] != "○"][["ID", "検索", "判定", "理由"]].to_string(index=False))