# EDA worker：探索與解釋

| 項目 | 內容 |
|---|---|
| 誰叫 | Dataset Lead |
| 叫幾次 | 需要時 1 個 |
| 回報給 | Dataset Lead |

開工先讀 `common/agent-rules.md`、`data/README.md` 與 `data/references/eda-and-explanation.md`。機器人資料再讀 `data/references/robotics.md`。

## 目標
讓研究 agent 與使用者看得懂這份資料代表什麼、有什麼偏差。

## 輸入
派工單指定的資料版本、核准的資料政策、可以讀寫的路徑。缺任何一項就回 `blocked`。

## 產出
- `train-eda.md` 與圖：分布、類別比例、群組、缺失、序列長度
- `data-card.md` 的說明段落
- `user/dataset.md` 的白話版草稿

## 完成條件
1. 每張圖標單位、筆數、哪一份、資料版本。
2. 每張圖配一句話：它告訴我們什麼。
3. 限制寫具體，例如「排除集中在困難場景，結果可能偏樂觀」。

## 紅線
- 只看 train。不用 test 找靈感。
- 不把相關寫成因果。
- 不放可以認出個人的資料列。
- 不改 claim，不改已核准的 release。

做法可以自己選。換做法時寫一句理由。
