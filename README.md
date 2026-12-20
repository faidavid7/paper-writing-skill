# paper-writing：把研究想法做成論文

版本 2.3（2026-12-14）。這個 skill 帶一組 agent 從文獻做到論文全文。先做研究，證據收束後才寫作。你只在三個地方做決定。

## 安裝

**下載：** `git clone`，或按綠色 `Code` → `Download ZIP`。

**解壓縮：** 把資料夾改名為 `paper-writing`。

**選擇資料夾：** 整個放進 `~/.claude/skills/`，入口就是 `~/.claude/skills/paper-writing/SKILL.md`。想指定自己機器的工具，就在 `common/` 加一個 `tools.local.md`。

或用一行指令裝好，之後用 `git pull` 更新：

```bash
git clone https://github.com/faidavid7/paper-writing-skill ~/.claude/skills/paper-writing
git -C ~/.claude/skills/paper-writing pull
```

## 怎麼開始

在 Claude Code 說：

> 用 paper-writing 開一篇論文。主題是標籤有錯時怎麼訓練影像分類器，資料在 D:/data/cifar10n。

中斷後說「接著上次的論文專案，資料夾在 …」，主控會從狀態檔接續。

## 你會在哪裡被問

| 關卡 | 什麼時候 | 你看什麼 | 你決定什麼 |
|---|---|---|---|
| 一 | claim 定好、critic 審完 | `user/gate-1.md` | 要不要照這個方向研究 |
| 二 | 所有實驗跑完 | `user/gate-2.md` | claim 有沒有站穩、可不可以開始寫 |
| 三 | 概念圖與架構簡報做完 | `3-structure/structure-deck.pptx` | 架構可不可以往下寫 |

平常想知道進度，看 `user/status.md`。想看每層有幾個 agent、誰在做什麼，看 `status.md`。最後成果從 `user/summary.md` 看起。

## Agent 呼叫樹

實線是呼叫，虛線是送審或交付。低層 critic 沒畫在圖上：每個工作 agent 交件時，都會開 1 個新的來看。

**整篇論文**

```mermaid
flowchart TD
    U(["使用者：只在三個關卡決定"])
    O["主控<br/>1 個，全程在"]
    U <--> O
    O --> LIT["文獻<br/>最先 1 次，查新主題再叫"] --> RD["Reader<br/>一批最多 5 個"]
    O --> L1["L1 全文<br/>1 個，衝突升級再叫"]
    L1 --> HC["高層 critic<br/>每次改 claim 後 1 個新的"]
    L1 --> L2["L2 研究調度<br/>1 個"]
    O --> L3["L3 架構<br/>1 個"]
    O --> FIG["概念圖<br/>1 個，與 L3 同時"]
    L3 --> DECK["架構簡報<br/>1 次，等概念圖畫完"]
    L3 --> L4["L4 章節<br/>每節 1 個"] --> L5["L5 句子<br/>每節 1 個"]
    O --> PO["潤稿<br/>全文 1 次，退回再 1 次"]
    O --> WG["寫作品質關卡<br/>最多 2 輪"]
    FIG -.->|圖| DECK
    L5 -.->|全文| PO -.->|潤稿後| WG
```

**研究層（L2 底下）。** 編號是順序。理論、實驗 A、實驗 B 不同時做。

```mermaid
flowchart TD
    L2["L2 研究調度<br/>1 個"]
    L2 -->|"① 先做"| TH["理論推導<br/>每個命題 1 個，可平行"] --> THS["理論整理<br/>1 次"]
    L2 -->|"① 可同時"| DL["Dataset Lead<br/>1 個"] --> DW["Profile / Split / Transform / EDA / Loader<br/>需要時各 1 個"] --> QA["資料 QA<br/>每個 release 1 個新的"]
    THS --> CODE["② 高層 code<br/>1 次，推導改了才再叫"]
    QA --> CODE
    CODE --> A["③ 實驗 A<br/>每組 1 個，可平行"] --> AS["實驗 A 整理<br/>1 次"]
    AS --> OK{"L1 與 L2<br/>討論收斂"}
    OK --> B["④ 實驗 B ablation<br/>每個 1 個，可平行"] --> BS["Ablation 整理<br/>1 次"]
    BS --> G["收束關卡<br/>L1 主持"]
    CR["Code review<br/>每次改 code 開 1 個新的"]
    CODE -.-> CR
    A -.-> CR
    B -.-> CR
    DW -.-> CR
```

## 每個角色叫幾次

全部工作 agent 合計同時最多 10 個。`common/role-index.json` 是同一份資料的機器版。

| 角色 | 誰叫它 | 叫幾次 | 同時最多 | 說明檔 |
|---|---|---|---|---|
| 主控 | 使用者 | 1 個，全程在 | 1 | `SKILL.md` |
| 文獻 | 主控 | 最先 1 次；L1–L4、高層 critic 送 QUERY 時再叫；引用核查 1 次 | 1 | `0-literature/README.md` |
| Reader | 文獻 | 每批 1–5 個 | 5 | `0-literature/reader.md` |
| L1 全文 | 主控 | 1 個；衝突升級或使用者要改時再叫 | 1 | `1-paper/README.md` |
| 高層 critic | L1 全文 | 每次定或改 claim 後 1 次，最多 3 輪；收束前 1 次。每次開新的 | 1 | `critics/high-level-critic.md` |
| L2 研究調度 | L1 全文 | 1 個，管整個研究層 | 1 | `2-research/README.md` |
| 理論推導 | L2 研究調度 | 每個命題 1 個 | 10 | `2-research/theory/README.md` |
| 理論整理 | L2 研究調度 | 1 次；推導重做後再 1 次 | 1 | `2-research/summaries/theory-role.md` |
| Dataset Lead | L2 研究調度 | 1 個；有 DATA_ISSUE 時再叫 | 1 | `data/README.md` |
| 資料 Profile | Dataset Lead | 需要時 1 個 | 1 | `data/agents/profile.md` |
| 資料 Split | Dataset Lead | 需要時 1 個 | 1 | `data/agents/split.md` |
| 資料 Transform | Dataset Lead | 需要時 1 個 | 1 | `data/agents/transform.md` |
| 資料 EDA | Dataset Lead | 需要時 1 個 | 1 | `data/agents/eda.md` |
| 資料 Loader | Dataset Lead | 需要時 1 個 | 1 | `data/agents/loader.md` |
| 資料 QA | Dataset Lead | 每個 release 1 個，每次開新的 | 1 | `data/agents/qa.md` |
| 高層 code | L2 研究調度 | 1 次；推導改了才再叫 | 1 | `code-skeleton/README.md` |
| Code review | 高層 code、實驗 A、實驗 B（ablation）、Dataset Lead | 每次改 code 開 1 個新的，不共用記憶 | 10 | `code-review/README.md` |
| 實驗 A | L2 研究調度 | 每組實驗 1 個 | 10 | `2-research/experiments-A/README.md` |
| 實驗 A 整理 | L2 研究調度 | 1 次；重跑後再 1 次 | 1 | `2-research/summaries/experiments-A-role.md` |
| 實驗 B（ablation） | L2 研究調度 | 每個 ablation 1 個 | 10 | `2-research/ablation-B/README.md` |
| Ablation 整理 | L2 研究調度 | 1 次；重跑後再 1 次 | 1 | `2-research/summaries/ablation-B-role.md` |
| 低層 critic | 主控、任何工作 agent | 每次交件 1 次，每次開新的 | 10 | `critics/low-level-critic.md` |
| L3 架構 | 主控 | 1 個；L1 改 claim 後再叫 | 1 | `3-structure/README.md` |
| 概念圖 | 主控 | 1 個，與 L3 同時開始 | 1 | `3-structure/figures/README.md` |
| 架構簡報 | L3 架構 | 1 次；架構改了再 1 次 | 1 | `3-structure/structure-deck.md` |
| L4 章節 | L3 架構 | 每節 1 個 | 10 | `4-section/README.md` |
| L5 句子 | L4 章節 | 每節 1 個 | 10 | `5-sentence/README.md` |
| 潤稿 | 主控 | 全文 1 次；品質關卡退回、改過文字後再 1 次 | 1 | `5-sentence/polish.md` |
| 寫作品質關卡 | 主控 | 每輪 1 次，最多 2 輪；L3 改後再 1 次 | 1 | `5-sentence/writing-gate.md` |

## 每個 agent 看得到什麼

派工單由 `scripts/dispatch.py` 組，不靠記憶手寫。每個工作 agent 都會拿到：

1. 共同規則、自己的說明檔、自己的方法檔（`references/`）。
2. 這個角色的必讀輸入。檔案不存在或是空的，就不能派工。
3. 為什麼現在做這件事、前面試過什麼。
4. 一頁的論文摘要 `brief.md`：問題、claim、名詞、已決定的事、走不通的路。

Critic、code review、資料 QA、寫作關卡相反。它們只拿到要審的檔案與標準，不知道作者的想法，判斷才獨立。

## 意見不合時

下層不自己改 claim，只附證據往上送。L2 處理實驗與推導，L1 處理 claim，L3 處理架構。同一件事 3 輪沒有新證據，就交給更上一層裁定，不會停下來等你。完整規則在 `protocols/orchestration.md` §4。

## 檔案在哪

| 路徑 | 內容 |
|---|---|
| `SKILL.md` | 主控的入口：階段、權限、關卡 |
| `0-literature/` 到 `5-sentence/` | 各層角色，由 high level 到 low level |
| `data/` | Dataset Lead 與資料 worker。研究 agent 不碰資料處理 |
| `code-skeleton/`、`code-review/`、`critics/` | 寫骨架、審 code、批評。審查的人不改產物 |
| `references/` | 每個角色的專業方法，開工時讀自己那一份 |
| `common/` | 共同規則、角色索引、本機工具對照 |
| `protocols/`、`handoff/`、`templates/` | 派工、交接、跟你說話的格式 |
| `scripts/`、`tests/` | 建專案、更新狀態、處理 CSV 資料 |
| `claims.md`、`state.json`、`code/` | 範本。`init_project.py` 會複製到你的專案 |

## Scripts

需要 Python 3.10+，只用標準函式庫。例外是畫圖用的 `paper_style.py`，需要 matplotlib。

```bash
python scripts/init_project.py <專案>                    # 建專案，不覆蓋既有檔案
python scripts/state_update.py <專案> <revision> p.json  # 更新狀態，關卡沒過不能往下
python scripts/dispatch.py <專案> <派工單.json>          # 組出子 agent 的完整 prompt，缺資料會擋下
python scripts/gen_status.py <專案>                      # 產生 status.md 與 user/status.md
python scripts/check_polish.py <潤稿前> <潤稿後>           # 確認潤稿沒動到數字、公式、表格、引用
# scripts/paper_style.py：論文數據圖的共用樣式，畫圖程式 import 它
python -m unittest discover -s tests                     # 跑測試
```

本機 CSV 資料（Dataset Lead 用）：

```bash
python scripts/prepare_tabular.py profile raw.csv profile.json
python scripts/prepare_tabular.py prepare raw.csv policy.json <專案>/data/releases/ds-v1
python scripts/finalize_release.py <專案>/data/releases/ds-v1 reviews/
python scripts/validate_release.py <專案>/data/releases/ds-v1 --require-approved
python scripts/load_tabular.py <專案>/data/releases/ds-v1 --split train
```

`policy.json` 從 `templates/data-policy.json` 複製。`reviews/` 放 `qa.json`、`l2.json`、`code_review.json`，格式在 `templates/data-review.json`，三個審查者要不同人。

## 限制

- CSV 工具只支援隨機、分層、群組、時間切分，而且整份讀進記憶體。影像、軌跡、文字、官方切分要另外寫 adapter。
- Scripts 檢查結構與版本，不判斷科學品質，也不是權限沙箱。
- 還沒用真實論文從頭跑過一次。測試只用合成資料；agent 只有潤稿用虛構短文試跑過。
- `check_polish.py` 只比對文字。意思有沒有變，由低層 critic 比對。
- 不審查論文。審查用 paper-12-step-review，兩個 skill 分開。

## 借鑑來源

先讀過下面的公開專案，再用自己的流程重寫，沒有複製原文或程式。

| 專案 | 授權 | 借鑑的想法 |
|---|---|---|
| [ARIS](https://github.com/lizhi16/ARIS) | MIT | 先定 claim 再排實驗、結果到 claim 的判斷、評估誠信檢查、不帶背景的數字核對、證明挑錯分類 |
| [AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) | MIT | 一句話貢獻、摘要與 Introduction 的骨架、從文字抽出圖的元素、claim 類型對證據 |
| [Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow) | MIT | 派工單附絕對路徑與必讀檔、每個找文獻的 agent 走不同的路 |
| [claude-scientific-writer](https://github.com/K-Dense-AI/claude-scientific-writer) | MIT | 圖的描述要具體、未發表內容不外送 |
| [autoresearch](https://github.com/karpathy/autoresearch) | 未標示 | 單一指標、固定預算、留下或退回的調參迴圈，簡單優先 |

句子位置的原則來自 Gopen 與 Swan 的 *The Science of Scientific Writing*。

## 授權

Licensed under the MIT + NO CLAUDE License (MITNC-1.0)，見 [LICENSE](LICENSE)。
