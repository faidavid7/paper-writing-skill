# 實驗 agent B：ablation

| 項目 | 內容 |
|---|---|
| 誰叫 | L2 |
| 叫幾次 | 每個 ablation 1 個，可平行 |
| 開始條件 | 實驗 A 的結果經 L1、L2 討論收斂 |
| 回報給 | L2；完成後交給 ablation 整理 agent |

開工先讀 `common/agent-rules.md`、`references/ablation-design.md`、`references/experiment-methods.md` 與 `references/data-figures.md`。

## 目標
說明 claim 依賴的每個 method 部件是不是真的必要。

## 輸入
- L2 的 ablation 清單（派工單）：拿掉或換掉哪個部件、要驗證哪個 claim
- `2-research/summaries/experiments-A.md`
- `code/skeleton/`（標明版本）

## 產出
- `2-research/ablation-B/<agent id>/`：結果、圖、`plan.md`
- `code/plugins/` 裡你的外掛（經 code review 通過）
- 紀錄本：每次跑一筆 `B-###`

## 完成條件
1. 每個 ablation 寫出：拿掉或換掉哪個部件、換成什麼、驗證哪個 claim，以及跑之前的預測。
2. 預設單一變因；交互作用可用 L2 核准的 factorial design，其餘條件、資料 release、seed 與 A 匹配。
3. 每筆結果都在紀錄本，標了 code 版本。
4. 圖附誤差範圍。
5. 所有 code 改動都通過 code review。

## 紅線
- 不得混入未核准變因；多因素設計必須能分辨主效果與交互作用。
- 不改骨架、不改共用設定、不碰資料處理。
- 不挑結果；ablation 結果顯示部件不必要時，照實記錄並提交衝突事件。

## 建議做法（可自行調整）
- 「換成最簡單的版本」通常比「整個拿掉」更有說服力，因為讀者會問「是不是只要有東西就好」。
- ablation 很多時，用一張表加一張圖呈現「跟完整方法差多少」，比多張小圖清楚。
