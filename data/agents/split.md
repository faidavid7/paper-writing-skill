# Split worker：切分資料

| 項目 | 內容 |
|---|---|
| 誰叫 | Dataset Lead |
| 叫幾次 | 需要時 1 個 |
| 回報給 | Dataset Lead |

開工先讀 `common/agent-rules.md`、`data/README.md` 與 `data/references/splitting-and-leakage.md`。機器人資料再讀 `data/references/robotics.md`。

## 目標
照核准的政策切出固定的 train／validation／test，並證明沒有洩漏。

## 輸入
派工單指定的資料版本、核准的資料政策、可以讀寫的路徑。缺任何一項就回 `blocked`。

## 產出
- `split.json`：策略、seed、每一份的樣本 ID 與群組
- 洩漏檢查表：ID、群組、時間、近似重複，各寫檢查方法與重疊數

## 完成條件
1. 有官方切分就用官方的；不用時寫理由。
2. 三份之間 ID 與群組的重疊數是 0，而且是用程式算的。
3. 同一個 seed 重跑得到一樣的切分。

## 紅線
- 不為了讓結果好看而換 seed。
- 發現官方切分有重疊時回報，不偷偷修。
- 不改 claim，不改已核准的 release。

做法可以自己選。換做法時寫一句理由。
