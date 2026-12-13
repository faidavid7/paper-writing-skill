# Loader worker：讀取介面

| 項目 | 內容 |
|---|---|
| 誰叫 | Dataset Lead |
| 叫幾次 | 需要時 1 個 |
| 回報給 | Dataset Lead |

開工先讀 `common/agent-rules.md`、`data/README.md` 與 `data/references/modalities.md`。機器人資料再讀 `data/references/robotics.md`。

## 目標
給研究 agent 一個固定的讀取方式，讓它們不用碰資料細節。

## 輸入
派工單指定的資料版本、核准的資料政策、可以讀寫的路徑。缺任何一項就回 `blocked`。

## 產出
- Loader code（放在 Dataset Lead 指定的路徑）
- 5 行以內的使用範例，寫進 `agent-brief.md`
- 測試結果：batch、shape、dtype、mask、label

## 完成條件
1. 範例實際跑過，附輸出。
2. 同一個 seed 兩次讀到的順序相同。
3. Code 通過新開的 code reviewer。

## 紅線
- Loader 裡不偷做清洗或重新切分。
- 讀 test 要明確開啟評估選項。
- 不改 claim，不改已核准的 release。

做法可以自己選。換做法時寫一句理由。
