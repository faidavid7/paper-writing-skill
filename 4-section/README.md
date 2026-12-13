# 4 章節層：L4 章節 agent

| 項目 | 內容 |
|---|---|
| 誰叫 | L3（關卡三通過後） |
| 叫幾次 | 每節 1 個，可平行（一批最多 10 個） |
| 可以開 | 這一節的 L5 句子 agent |
| 可以查 | 文獻庫 |
| 回報給 | L3 |

開工先讀 `common/agent-rules.md` 與 `references/section-planning.md`。

## 目標
決定這一節要講哪些事、用什麼順序講，讓 L5 只要專心把它寫順。

## 輸入
- `3-structure/outline.md` 裡這一節的那一列
- `claims.md`、三份研究整理、`convergence-report.md`
- 概念圖與實驗圖
- 文獻庫
- 寫作品質關卡的 7 項標準（`5-sentence/writing-gate.md`）

## 產出
這一節的要點檔（`4-section/intro.md`、`method.md`、`experiments.md` 等；其他節照同樣格式新增）：

| # | 要點（1 句） | 回答讀者什麼問題 | Claim@版本 | 證據編號（強／弱） | 怎麼接到下一點 | 圖表 |
|---|---|---|---|---|---|---|

## 完成條件
1. 每個要點 1 句，而且都對到 outline 這一節要回答的問題。
2. 每個陳述事實的要點都有證據（紀錄本編號或文獻 id）。
3. 這一節 outline 列的 claim 都有要點撐。
4. 要點的順序讀起來是連貫的：前一點引出下一點。
5. 低層 critic 的意見都處理過（採用或寫理由）。

## 紅線
- **不改 claim 的說法。** claim 撐不住時，提交衝突事件交 L1。
- 不加 outline 沒有的 claim 或結果。
- 不寫成段落；段落是 L5 的工作。
- 引用只用文獻庫裡 `checked: true` 的 paper。

## 建議做法（可自行調整）
- 以寫作品質關卡的 7 項標準為目標，想想 reviewer 讀這一節會問什麼。
- Introduction 常見的順序：問題與重要性 → 直覺解法為什麼不夠 → 我們的想法 → 貢獻列表。這只是常見做法，不是規定。
- Method 的每個設計，寫出動機與對應的推導。
- Experiments 的每個實驗，寫出它回答哪個 claim。
