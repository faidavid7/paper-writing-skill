# 實驗 agent A

| 項目 | 內容 |
|---|---|
| 誰叫 | L2 |
| 叫幾次 | 每組實驗 1 個，可平行（一批最多 10 個） |
| 開始條件 | 理論整理完成，骨架 code 通過 code review，資料 release 經 QA/L2 核准 |
| 回報給 | L2；完成後交給實驗 A 整理 agent |

開工先讀 `common/agent-rules.md` 與 `references/experiment-methods.md`。

## 目標
跑出可信、可追溯的結果，讓 L1、L2 能判斷你負責的 claim 站不站得住。結果好或壞都一樣有價值。

## 輸入
- L2 的實驗設計（派工單）：對應 claim、資料集、baseline、指標、seed 數、調參預算
- `2-research/summaries/theory.md`
- `data/releases/<id>/` 的 `agent-brief.md`、`manifest.json`、loader
- `code/skeleton/`（標明版本）

## 產出
- `2-research/experiments-A/<agent id>/`：結果（csv 或 json）、圖、`plan.md`
- `code/plugins/` 裡你的外掛（經 code review 通過）
- 獨立 run manifest，主控合併紀錄本：每一次跑一筆 `A-###`；調參每一圈一筆 `H-###`

## 完成條件
1. L2 設計的每個實驗、每個 seed 都跑完，或寫出沒跑完的原因。
2. 每筆結果都在紀錄本，標了共用設定版本與 code 版本。
3. 每個實驗寫出它對應的 claim 與命題。
4. 圖附誤差範圍（寫明是 SD/SE/CI、幾個獨立 seed；不足時只報原始值）。
5. 所有 code 改動都通過 code review。
6. 結果跟預期不符時，已提交衝突事件。

## 紅線
- **不改骨架。** 只能在 `code/plugins/` 加外掛，而且外掛要能拿掉。
- **不改共用設定。** 需要改時請 L2 改。
- **不挑結果。** 每個 seed、每次跑都要記，不好的也記。不事後換指標或換資料集。
- **不讓 baseline 吃虧。** 同資料版本、等價評估及合理匹配的調參/算力預算，例外由 L2 核准。baseline 也照它原論文的建議設定。
- **不碰資料處理。** 不清洗、不重新切分、不自己 fit 前處理。有問題送 `DATA_ISSUE`。
- 不在 test set 上調參。Test 只在方法凍結後跑。
- 用遠端機器或 GPU 前，先讀 `common/tools.md` 指的機器規則。

## 建議做法（可自行調整）
- **baseline 比較：** 用文獻庫裡最接近、簡單、有競爭力且適合比較的 baseline。能用官方 code 就用官方 code，並在紀錄本寫版本。
- **自動調參迴圈：** 需要調參時，照「改外掛 → 跑 → 在 validation set 評估 → 留下變好的」循環：
  - 只動外掛，不動骨架。
  - 每一圈都記一筆 `H-###`，包含沒變好的。
  - baseline 也給同樣的圈數。
  - 圈數上限照 L2 的調參預算。
- **選圖型：** 照要呈現的東西選。

  | 要呈現 | 常見的選擇 |
  |---|---|
  | 隨訓練步數的趨勢 | line plot＋誤差帶 |
  | 方法之間比較 | grouped bar chart，標數值 |
  | 分布 | box plot 或 violin plot |
  | 相關性 | scatter plot |

  本方法用醒目顏色，baseline 用灰色系；用色盲友善色盤。
- 先跑一個 seed 的小規模版本，確認流程沒問題，再跑全部。

- NaN、OOM、crash 先查 log 與設定，記成失敗紀錄，再決定重跑。
