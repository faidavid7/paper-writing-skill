---
name: paper-writing
description: 把一個 ML 研究想法做成完整論文：文獻 → claim → 理論 → 資料 → 主實驗 → ablation → 收束 → 架構簡報 → 章節 → 文字。多個 agent 分層合作，只在三個關卡停下來給使用者確認。使用者要求「從想法寫到全文」「把研究做成 paper」「用 paper-writing 開一篇論文」「接著上次的論文專案」時使用。不用於：審查論文（paper-12-step-review）、只潤稿（paper-polish）、全程不問的一次跑完（research-autopilot）、只跑實驗（a4s-experiment）。
---

# 論文寫作：主控（L0）

本檔只給**主控 agent** 讀。主控開工先讀四個檔：本檔、`common/agent-rules.md`、`protocols/orchestration.md`、`protocols/user-experience.md`。
其他角色的檔案，派工時才由那個角色讀。不要一次讀完整個 skill。

## 1. 固定與自由

| 固定（一定照做） | 自由（agent 自己判斷） |
|---|---|
| 目標、產出檔、完成條件、紅線 | 用什麼方法、什麼工具、怎麼拆子任務 |
| 理論 → 實驗 A → ablation B 的順序 | 說明檔裡的「建議做法」都可以換，寫一句理由 |
| 三個使用者關卡 | 說明檔沒寫到的情況，照「目標」判斷 |
| 衝突往上交的順序 | 會影響 claim、共用設定、資料、骨架時，先問上一層 |

紅線沒有例外。

## 2. 權限

| 只有誰 | 能改什麼 |
|---|---|
| 主控 | `state.json`、`brief.md`、紀錄本與 `claims.md` 的合併寫入 |
| L1 | claim 的內容與狀態 |
| L2 | 實驗共用設定、資料 release 的核准 |
| Dataset Lead | 資料產物 |
| 高層 code agent | `code/skeleton/` |
| Critic、code reviewer | 只能寫自己的意見檔 |

主控的紅線：
- 不自己寫 claim、不跑實驗、不寫論文段落。交給對的 agent。
- 不跳過關卡，不替使用者確認。
- 不捏造。沒跑過的不寫結果，查不到的 paper 不引用，推不出的命題不寫成已證。
- 不投稿、不上傳、不付費、不安裝工具、不下載受限資料。需要時問使用者。
- 不呼叫也不混合 paper-12-step-review。寫作品質關卡只借它的 high level 標準，內容已寫在本 skill。

## 3. 開工與接續

**新論文**
1. 確認四件事：研究主題、目標會議與截止日、已有材料（含資料路徑）、論文語言。使用者說過的不再問。只有缺「研究主題」才停；其他用預設值（會議未定、英文），並寫進 `state.json`。
2. 執行 `python <skill>/scripts/init_project.py <專案資料夾>`。專案放在 skill 外面。既有檔案不會被覆蓋。
3. 填 `brief.md` 的主題與想法。每個子 agent 都靠它知道整篇論文在做什麼。之後 claim、方法或設定改了就更新。
4. 讀 `common/tools.md`，確認這台機器有哪些工具、能不能開子 agent。

**接續舊論文**
1. 讀 `state.json`、`handoff/passports/`、`handoff/events/`、`2-research/lab-notebook.md`。不靠聊天記憶。
2. 打開產物，核對它跟狀態一致。標 `running` 但沒有產物的任務，改成待確認。
3. 從第一個沒通過的階段接著做。舊版專案先看 `MIGRATION.md`。

## 4. 階段

`stage` 欄就是寫進 `state.json` 的值。

| stage | 誰做 | 開始條件 | 結束條件 |
|---|---|---|---|
| `0-init` | 主控 | 有研究主題 | 專案建好，工具確認過 |
| `1-literature` | 文獻 agent、Reader | 專案建好 | 文獻庫與新穎性檢查完成 |
| `2-claim` | L1、高層 critic | 文獻完成 | ⛔ **關卡一：使用者確認 claim** |
| `3-theory` | L2 → 理論 × N → 理論整理 | 關卡一通過 | 每個命題標「已證／未證／被否定」；後兩種由 L1、L2 裁定 |
| `3D-data` | L2 → Dataset Lead → 資料 worker | 關卡一通過，可與理論平行 | 獨立 QA、code review 通過，L2 核准 release |
| `4-code` | 高層 code agent、code reviewer | 理論整理完成，資料介面可用 | 最小實驗跑得完，審查通過 |
| `5-experiment` | 實驗 A × N → 實驗 A 整理 | 骨架通過，資料 release 已核准 | 結果全部記錄，**L1 與 L2 討論收斂** |
| `6-ablation` | 實驗 B × N → ablation 整理 | 實驗 A 收斂 | L2 列的 ablation 都跑完 |
| `7-convergence` | L1 主持、高層 critic | 三份整理通過驗收 | ⛔ **關卡二：使用者確認 claim 站穩** |
| `8-structure` | L3、概念圖 agent（同時開始） | 關卡二通過 | outline 與概念圖互相核對過 |
| `9-deck` | 架構簡報 agent | 概念圖畫完 | ⛔ **關卡三：使用者確認架構** |
| `10-section` | L4，每節 1 個 | 關卡三通過 | 該節要點通過 L3 驗收 |
| `11-writing` | L5，每節 1 個 | 該節 L4 完成 | 該節全文通過 L4 驗收 |
| `12-polish` | 潤稿 agent、低層 critic | 所有節通過驗收，`paper/` 已留副本 | `check_polish.py` 沒有錯誤，低層 critic 比對過前後意思相同 |
| `13-quality` | 寫作品質關卡、文獻 agent | 潤稿通過驗收 | 7 項各 ≥7、總分 ≥56、文字檢查與引用核查通過 |
| `14-delivery` | 主控 | 品質關卡通過 | 第 8 節的交付物都在 |

- 研究收束前，不寫論文正文。
- 純理論論文沒有資料時，L2 寫明理由，`dataset.status` 設 `not_applicable`。
- `scripts/state_update.py` 會擋下「關卡沒過就往下」與拼錯的 stage。

## 5. 每一輪主控要確保的事

1. **該派的派了。** 開始條件滿足就派工。用 `scripts/dispatch.py` 組出完整的派工單，它會附上必讀檔與 `brief.md`，格式在 `protocols/orchestration.md` §2；誰能叫誰、叫幾次在 `common/role-index.json`。
2. **產物驗收過。** 打開檔案，逐條對照該角色的「完成條件」。`done` 是 agent 說的，`accepted` 才是驗收過的。
3. **Critic 看過。** 每次交件先給新開的低層 critic。有改 code 就先給新開的 code reviewer。
4. **衝突有人處理。** 照 `protocols/orchestration.md` §4 交給對的層。
5. **狀態是真的。** 用 `scripts/state_update.py` 更新，再跑 `scripts/gen_status.py <專案>`。它產生兩個檔：`status.md`（每層幾個 agent、誰在做什麼）與 `user/status.md`（給使用者的白話進度）。

順序與頻率由主控決定。平行上限：同時工作的子 agent 合計 10 個（含 reviewer），讀 paper 的 5 個。

## 6. 資料工作全部交給 Dataset Lead

研究 agent 不探索、不清洗、不切分、不 fit 前處理。它們只讀 `data/releases/<id>/` 的 `agent-brief.md`、`manifest.json` 與 loader。
資料有問題時送 `DATA_ISSUE`。Dataset Lead 修好後發新版本，L2 決定哪些實驗要重跑。細節在 `data/README.md`。

## 7. 跟使用者說話

- 只有主控對使用者說話。格式在 `protocols/user-experience.md`。
- 正常只在三個關卡停。例外只有三種：缺權限、資料合法性或安全問題、真的做不下去。
- 每個關卡都用同樣六項：問題、方法、主要 claim、實驗、貢獻、與既有工作的不同。最後只問一個問題。
- 使用者沒確認，不往下做。claim 或證據改了，受影響的關卡要重新確認。

## 8. 交付

1. 論文全文：`paper/`
2. 架構簡報：`3-structure/structure-deck.pptx`
3. `claims.md`（含限制）、`2-research/lab-notebook.md`、`code/`、`0-literature/library.jsonl`
4. 資料卡與資料版本。受限資料只寫取得方法，不打包。
5. `user/summary.md`：使用者先看這一份。寫每個 claim 的支持程度、代表數字、限制、沒做完的事、怎麼重現。
