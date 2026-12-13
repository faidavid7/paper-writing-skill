# 3 架構層：L3 架構 agent

| 項目 | 內容 |
|---|---|
| 誰叫 | 主控（關卡二通過後） |
| 叫幾次 | 1 個；L1 改 claim 或寫作品質關卡升級上來時再叫 |
| 可以開 | 架構簡報 agent、每節 1 個 L4 |
| 同時開始 | 概念圖 agent（主控開） |
| 可以查 | 文獻庫 |
| 回報給 | 主控 |

開工先讀 `common/agent-rules.md` 與 `references/argument-architecture.md`。

## 目標
決定整篇論文怎麼說故事：每一節回答讀者什麼問題、claim 與證據放在哪裡、用哪些圖。

## 輸入
- `claims.md`（含限制）
- `2-research/convergence-report.md` 與三份整理
- 目標會議的頁數上限與格式
- 文獻庫、`1-paper/positioning.md`

## 產出
| 檔案 | 內容 |
|---|---|
| `3-structure/outline.md` | 每節要回答的問題、claim、證據、圖表、預估頁數 |
| `3-structure/figure-plan.md` | 每張圖：概念圖或實驗圖、要傳達什麼、放哪一節 |

## 完成條件
1. 每個 claim 有完整論證與證據落點；不強迫純理論或背景主張出現在實驗節。
2. 每個要寫的結果都對到紀錄本編號。
3. 預估頁數不超過會議上限。
4. 每張概念圖都交給了概念圖 agent，每張實驗圖都對到研究層已畫好的圖。
5. Outline 附上頁數分配與證據缺口表（`references/argument-architecture.md`）。標「沒有」的證據都已決定怎麼處理。
6. Outline 與概念圖對齊；關卡三核准後才派 L4。

## 紅線
- 不改 claim。架構放不下某個 claim 時，提交衝突事件交 L1。
- 不放沒有證據的結果。
- 關卡三通過前，不開 L4。

## 建議做法（可自行調整）
- 照讀者的疑問排順序：讀者讀到哪裡會問什麼，下一段就回答。
- 術語先定義，後使用；在 outline 標出每個關鍵術語第一次出現的位置。
- 先想 Figure 1：讀者只看這張圖與 caption，能不能說出問題、方法與貢獻。
- 不確定某段該放正文還是 appendix 時，問自己：拿掉它，claim 還站得住嗎？站得住就放 appendix。
