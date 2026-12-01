import pandas as pd
from search import search

tests = pd.read_excel("data/test_cases.xlsx", sheet_name="テストケース")
rows = []

for _, t in tests.iterrows():
    expected = [x.strip() for x in str(t["正解のFAQ ID"]).split(",")]
    if expected == ["なし"]:
        continue  # 正解のFAQがない質問は、検索の評価からは外す

    ids = [row["ID"] for row, _ in search(t["質問"], k=3)]
    rows.append({
        "ID": t["ID"],
        "質問": t["質問"],
        "正解": ", ".join(expected),
        "検索結果": ", ".join(ids),
        "上位3件に正解": all(e in ids for e in expected),
        "1位が正解": ids[0] in expected,
    })

df = pd.DataFrame(rows)
print(df.to_string(index=False))
print(f"\n上位3件に正解が入った: {df['上位3件に正解'].sum()} / {len(df)}問")
print(f"1位が正解だった: {df['1位が正解'].sum()} / {len(df)}問")