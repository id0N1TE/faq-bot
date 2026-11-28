import pandas as pd

faq = pd.read_excel("data/general_faq.xlsx", sheet_name="FAQ")

print(faq.shape)   # (行数, 列数)
print(faq.head())  # 先頭5行

# キーワードで探してみる
while True:
    keyword = input("キーワード> ")
    if keyword == "exit":
        break
    hits = faq[faq["質問"].str.contains(keyword) | faq["回答"].str.contains(keyword)]
    print(f"{len(hits)}件見つかりました")
    for _, row in hits.iterrows():
        print(f"[{row['ID']}] {row['質問']}")
        