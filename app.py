import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from search import search

load_dotenv()

MODEL = "gemini-3.6-flash"

SYSTEM_PROMPT = """あなたは「サンプル証券」のカスタマーサポート担当です。
- 必ず【参考FAQ】の内容だけに基づいて答えてください。
- 【これまでの会話】は、質問の「それ」「さっきの」などが何を指すかを理解するために使ってください。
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
    # --- 新しい質問を履歴に入れる前に、過去の会話を取り出しておく ---
    past_questions = [m["content"] for m in st.session_state.messages if m["role"] == "user"]
    last_question = past_questions[-1] if past_questions else ""
    recent = st.session_state.messages[-4:]  # 直近2往復
    history_text = "\n".join(
        f"{'お客様' if m['role'] == 'user' else '担当者'}: {m['content']}" for m in recent
    ) or "なし"

    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        # 検索：前の質問とつなげて探す（「それ」対策）
        search_query = f"{last_question} {question}".strip()
        with st.spinner("FAQを検索しています..."):
            hits = search(search_query, k=3)
        context = "\n\n".join(
            f"[{row['ID']}] Q: {row['質問']}\nA: {row['回答']}" for row, _ in hits
        )
        prompt = (
            f"【参考FAQ】\n{context}\n\n"
            f"【これまでの会話】\n{history_text}\n\n"
            f"【お客様の質問】\n{question}"
        )

        # 回答を少しずつ表示する（ストリーミング）
        stream = client.models.generate_content_stream(
            model=MODEL, contents=prompt, config=config
        )
        answer = st.write_stream(chunk.text or "" for chunk in stream)

        # 根拠のFAQを折りたたみで表示
        with st.expander("参照したFAQ"):
            st.caption(f"検索に使った文: {search_query}")
            for row, score in hits:
                st.markdown(f"**[{row['ID']}] {row['質問']}**（類似度 {score:.2f}）\n\n{row['回答']}")

    st.session_state.messages.append({"role": "assistant", "content": answer})