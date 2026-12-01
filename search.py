import os
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()

EMBED_MODEL = "gemini-embedding-2"
CACHE_PATH = "data/faq_vectors.npy"  # ベクトル化した結果の保存先

faq = pd.read_excel("data/general_faq.xlsx", sheet_name="FAQ")

if os.path.exists(CACHE_PATH):
    # 保存済みならファイルから読むだけ（APIを呼ばない）
    faq_vectors = np.load(CACHE_PATH)
else:
    # 初回だけ、FAQを1件ずつベクトル化して保存する
    docs = [f"title: {row['質問']} | text: {row['回答']}" for _, row in faq.iterrows()]
    faq_vectors = []
    for doc in docs:
        r = client.models.embed_content(model=EMBED_MODEL, contents=doc)
        faq_vectors.append(r.embeddings[0].values)
    faq_vectors = np.array(faq_vectors)
    np.save(CACHE_PATH, faq_vectors)


def search(question, k=3):
    """質問に意味が近いFAQを上位k件返す"""
    q = client.models.embed_content(
        model=EMBED_MODEL, contents=f"task: search result | query: {question}"
    )
    q_vector = np.array(q.embeddings[0].values)
    # コサイン類似度（1に近いほど意味が近い）
    scores = faq_vectors @ q_vector / (
        np.linalg.norm(faq_vectors, axis=1) * np.linalg.norm(q_vector)
    )
    top = np.argsort(scores)[::-1][:k]
    return [(faq.iloc[i], scores[i]) for i in top]


if __name__ == "__main__":
    print(f"FAQ {len(faq_vectors)}件を読み込みました")
    while True:
        question = input("質問> ")
        if question == "exit":
            break
        for row, score in search(question):
            print(f"{score:.3f} [{row['ID']}] {row['質問']}")