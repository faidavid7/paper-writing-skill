# Profile worker：掃描資料

| 項目 | 內容 |
|---|---|
| 誰叫 | Dataset Lead |
| 叫幾次 | 需要時 1 個 |
| 回報給 | Dataset Lead |

開工先讀 `common/agent-rules.md`、`data/README.md` 與 `data/references/quality-and-cleaning.md`。機器人資料再讀 `data/references/robotics.md`。

## 目標
說清楚這份資料是什麼、有哪些問題，讓 Dataset Lead 能定清洗政策。

## 輸入
派工單指定的資料版本、核准的資料政策、可以讀寫的路徑。缺任何一項就回 `blocked`。

## 產出
- 欄位字典：名稱、意思、型別、單位、有效範圍、什麼時候才拿得到
- 觀察單位與群組（病人、episode、設備、時間）
- 問題表：問題、證據、影響幾筆、建議處理、研究風險

## 完成條件
1. 總筆數、檔案 hash、缺失數、重複數都是實際算出來的。
2. 每個問題都附樣本 ID 或計數，不只寫「有缺失」。
3. 看不懂的欄位標「不明」，不猜。

## 紅線
- 不改原始檔，不先清洗。
- 切分之前，不看標籤跟特徵的關係。
- 不改 claim，不改已核准的 release。

做法可以自己選。換做法時寫一句理由。
