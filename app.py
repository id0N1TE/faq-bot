import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from search import search

load_dotenv()

MODEL = "gemini-3.6-flash"

SYSTEM_PROMPT = """あなたは「サンプル証券」のカスタマーサポート担当です。
- 必ず【参考FAQ】の内容だけに基づいて答えてください。
- 【参考FAQ】に答えがない場合は推測せず、答えられない旨を伝えて、カスタマーセンターへの問い合わせを案内してください。
- 丁寧な敬語で、簡潔に答えてください。
- 個別銘柄の売買のおすすめや、将来の値動きの予想はしないでください。"""


@st.cache_resource  # 画面を操作するたびに作り直さないようにする
def get_client():
    return genai.Client()


client = get_client()
config = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    thinking_config=types.ThinkingConfig(thinking_level="low"),
)

st.title("💬 サンプル証券 AIチャット")
st.caption("口座開設・NISA・入出金などのご質問にお答えします")

# 会話履歴を覚えておく箱
if "messages" not in st.session_state:
    st.session_state.messages = []

# これまでの会話を表示
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 新しい質問が来たとき
if question := st.chat_input("ご質問を入力してください"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("FAQを検索しています..."):
            hits = search(question, k=3)
        context = "\n\n".join(
            f"[{row['ID']}] Q: {row['質問']}\nA: {row['回答']}" for row, _ in hits
        )
        prompt = f"【参考FAQ】\n{context}\n\n【お客様の質問】\n{question}"

        # 回答を少しずつ表示する（ストリーミング）
        stream = client.models.generate_content_stream(
            model=MODEL, contents=prompt, config=config
        )
        answer = st.write_stream(chunk.text or "" for chunk in stream)

        # 根拠のFAQを折りたたみで表示
        with st.expander("参照したFAQ"):
            for row, score in hits:
                st.markdown(f"**[{row['ID']}] {row['質問']}**（類似度 {score:.2f}）\n\n{row['回答']}")

    st.session_state.messages.append({"role": "assistant", "content": answer})