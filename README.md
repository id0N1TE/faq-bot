# faq-bot: A RAG Chatbot for Securities Company FAQs

A chatbot that answers customer questions using the FAQ (27 entries) of "Sample Securities", a fictional securities company.
It is built on **RAG (Retrieval-Augmented Generation)**: it searches for the FAQ entries closest in meaning to the question, and the LLM answers using only those entries as its source.

> This is a personal learning project. The company name and all FAQ details, such as processing times and fees, are fictional. The FAQ data and the chatbot's answers are in Japanese.

## Features

- **Semantic FAQ search**: finds the right FAQ even when the wording differs (e.g. "I want to take money out" finds the FAQ about "withdrawals")
- **Grounded answers**: shows the FAQ entries it used alongside each answer
- **No guessing**: if the FAQ has no answer, it does not make one up and refers the customer to the support center instead
- **No investment advice**: declines to recommend specific stocks or predict market movements
- **Follow-up questions**: understands questions like "I want to start NISA" → "How many days does that take?"
- **Streaming output**: shows the answer as it is generated, so the wait feels shorter

## How It Works

```mermaid
flowchart LR
    Q["Customer question<br>(app.py)"] --> S["Search<br>(search.py)"]
    D[("FAQ data<br>general_faq.xlsx<br>faq_vectors.npy")] --> S
    S -->|Top 3 FAQ entries| P["Build prompt<br>FAQ + conversation + question"]
    P --> L["Generate answer<br>(Gemini)"]
    L --> A["Show answer and<br>referenced FAQ"]
```

1. **Search**: converts each FAQ entry and the question into vectors (lists of numbers that represent meaning) and retrieves the top 3 entries by cosine similarity
2. **Build prompt**: passes the retrieved FAQ entries, the recent conversation and the question to the LLM
3. **Generate answer**: a system prompt sets the rules, such as "answer only from the reference FAQ" and "do not guess when the answer is not there"

## Tech Stack

| Purpose | Technology |
| --- | --- |
| Language | Python 3.14 |
| Answer generation | Gemini API (gemini-3.6-flash) |
| Embeddings | Gemini API (gemini-embedding-2) |
| User interface | Streamlit |
| Data processing | pandas, NumPy |

## Project Structure

```
faq-bot/
├── app.py              # Chat interface (Streamlit)
├── search.py           # FAQ embedding and search
├── rag.py              # Search + answer generation (for trying it in the terminal)
├── eval.py             # Automated grading with test questions (LLM-as-a-Judge)
├── eval_search.py      # Evaluation of search only
├── chat.py             # First exercise: calling an LLM through the API
├── read_faq.py         # Exercise: reading Excel and keyword search
├── requirements.txt
└── data/
    ├── general_faq.xlsx   # 27 FAQ entries (fictional)
    └── test_cases.xlsx    # 20 test questions
```

## Getting Started (Windows / PowerShell)

1. Clone the repository and move into the folder

   ```
   git clone https://github.com/newtone39/faq-bot.git
   cd faq-bot
   ```

2. Create a virtual environment and install the libraries

   ```
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Create an API key in [Google AI Studio](https://aistudio.google.com/) and put it in a `.env` file

   ```
   GEMINI_API_KEY=your_api_key
   ```

4. Start the chat interface (it opens `http://localhost:8501` in your browser)

   ```
   streamlit run app.py
   ```

To try it in the terminal, run `python rag.py`. To evaluate the search, run `python eval_search.py`.
On the first run, the FAQ entries are embedded and saved to `data/faq_vectors.npy`, which later runs reuse. Delete this file whenever you edit the FAQ.

## Evaluation

To find out why an answer went wrong, **search** and **answers** are evaluated separately.

| Search | Answer | Meaning | What to fix |
| --- | --- | --- | --- |
| ○ | × | The right FAQ was retrieved but the answer was wrong (generation error) | The system prompt |
| × | × | The right FAQ was not retrieved (search error) | The search method |

**Search results** (`eval_search.py`, 15 test questions that have a correct FAQ entry)

| Metric | Result |
| --- | --- |
| Correct FAQ in the top 3 | 15 / 15 |
| Correct FAQ ranked first | 15 / 15 |

These conditions are easier than real business data: there are only 27 FAQ entries, their topics are clearly distinct, and I wrote the test questions myself. Accuracy is likely to drop as the FAQ grows and similar entries appear.

Automated grading of answers (`eval.py`) is implemented, but it has not yet run on all questions because of the Gemini API free tier's rate limits (such as 5 requests per minute).

## What I Focused On

- **Evaluating search and answers separately**: at first, a bug in the search meant every question referenced the same FAQ entry. The chatbot honestly answered "I don't have that information", so looking at the answers alone suggested a prompt problem. Because the referenced FAQ entries were displayed, I could quickly trace the problem to the search.
- **Handling follow-up questions**: the search combines the previous question with the current one, and the recent conversation is passed to the LLM, so it can tell what "that" refers to. Having the LLM rewrite the question for search (query rewriting) would be more accurate, but it doubles the number of API calls, so I prioritized speed and cost this time.
- **Reducing API calls**: the FAQ vectors are saved to a file and reused, and requests that hit the rate limit wait and retry automatically.

## Future Work

- Try query rewriting and compare accuracy in conversations where the topic changes suddenly
- Add more FAQ entries and check search accuracy when similar entries exist (and consider combining it with keyword search)
- Run automated grading on all questions and measure how the chatbot handles questions outside the FAQ and requests for investment advice

## About Development

I built this in about two weeks while consulting an AI assistant.
