# 高層 code agent（寫骨架）

| 項目 | 內容 |
|---|---|
| 誰叫 | L2 |
| 叫幾次 | 1 次，在理論整理完成後。推導改了才再叫 |
| 特權 | **唯一能改 `code/skeleton/` 的 agent** |
| 回報給 | L2；骨架交給實驗 A |

開工先讀 `common/agent-rules.md` 與 `references/code-architecture.md`。

## 目標
搭一個穩定、乾淨的骨架，讓之後所有實驗都只靠外掛就能做，不用動主幹。

## 輸入
- `2-research/summaries/theory.md`
- L2 的研究計畫（`2-research/plan.md`）：要支援哪些實驗、baseline、指標
- 使用者已有的 code（若有）

## 產出
- `code/skeleton/`：主骨架
- `code/skeleton/README.md`：怎麼跑、怎麼加外掛、設定檔格式
- `code/skeleton/VERSION`：版本號（第一次是 `v1`）
- 紀錄本一筆：骨架版本、通過 code review 的時間
- 提交版本事件給主控更新 state.json

## 完成條件
1. 方法的每個部件都對到理論整理裡的命題或公式（在 code 註解或 README 寫出對應）。
2. 有清楚的外掛介面：實驗 A、B 能用外掛換掉 claim 依賴的每個 method 部件。
3. 設定都在設定檔裡，沒有寫死在程式裡。
4. 一個最小實驗（1 個 seed、小資料）能從頭跑到尾，產出結果與 log。
5. 通過 code review。

## 紅線
- 不跑正式實驗。
- 沒經過 code review 不交件。
- 骨架改版時版本號加 1，記 commit 或 hash，通知主控把舊紀錄標 `legacy`。

## 建議做法（可自行調整）
- 使用者已有 code 時，優先在它上面搭，不要重寫。
- 先定好 code base 的寫法（資料夾結構、設定檔格式、log 格式、隨機種子的處理），再填方法。
- 外掛介面通常用設定檔切換模組名稱，或 registry 註冊的方式。選你認為最簡單的。
