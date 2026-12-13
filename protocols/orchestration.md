# 派工、狀態、衝突與版本（主控讀）

## 1. 誰能開 agent

- 每個角色邏輯上可以開自己下面的角色。關係寫在 `common/role-index.json` 的 `callers`。
- 子 agent 在這個環境開不了子 agent 時，由它寫派工單，**主控代開**，`parent_id` 仍寫原來的上層。
- 環境完全不能開子 agent 時，改成依序執行。這時 critic 與 reviewer 不算獨立審查，要寫進通關紀錄，並在下一個關卡告訴使用者。
- 派工前檢查四件事：輸入已 `accepted`、可寫路徑不跟別人重疊、沒有超過平行上限、沒有互相等待。
- 10 個名額要留給 reviewer。等子任務的上層 agent 不佔名額。
- 重試用新的 `attempt_id`，舊紀錄留著。

## 2. 派工單

子 agent 只看得到派工單。**資料給太少，它就會猜。** 所以派工單由 script 組，不靠記憶手寫：

1. 上層複製 `templates/task.json`，填好後存成 `handoff/tasks/<task_id>.json`。
2. 主控跑 `python scripts/dispatch.py <專案> handoff/tasks/<task_id>.json`。
3. 把印出來的整段文字當成子 agent 的 prompt，不刪減。

Script 會自動加上：角色檔與方法檔的完整路徑、這個角色的必讀輸入（`common/role-index.json` 的 `inputs`）、整篇論文的摘要（`brief.md`）。
必讀檔不存在或是空的、`context` 沒填，它就報錯。這時先補資料，不要繞過它手寫 prompt。

上層要自己寫好的欄位：

| 欄位 | 寫什麼 | 太少的例子 | 夠的例子（虛構） |
|---|---|---|---|
| `goal` | 做完後能判斷什麼 | 跑實驗 | 用 CIFAR-10N 的結果判斷 C1 站不站得住 |
| `context` | 上游的結論、為什麼現在做、結果會影響誰。3–6 句 | 理論做完了 | P2 已證，但只在錯誤率低於 50% 時成立。所以這次要跑 20%、40%、60% 三種。60% 預期會失敗，這會決定 C1 的範圍 |
| `tried` | 前面試過、失敗的做法與紀錄編號 | （空白） | H-003 把學習率調到 0.1 會發散 |
| `inputs` | 角色固定輸入以外，這次要多讀的檔 | （空白） | `2-research/theory/P2.md` |
| `write_paths` | 可以寫的路徑 | `code/` | `2-research/experiments-A/expA-2/`、`code/plugins/A2-*` |
| `acceptance` | 這次特有的完成條件，要能檢查 | 做好 | 指定的 5 個 seed 都跑完，每次 run 一個 `run.json` |

只寫目標、背景與界線。不規定每一步怎麼做。

**要獨立判斷的角色**（role-index 裡 `cold: true`：兩種 critic、code review、資料 QA、寫作關卡）相反。`context` 與 `tried` 要留空，script 也不附摘要。只給它們要審的檔案（寫在 `inputs`）與標準。低層 critic 再填 `review_role`，script 會附上被審角色的完成條件。不告訴它們作者的想法、上一輪的分數、或我們希望的結果。

### `brief.md`
主控維護，一頁以內。它讓每個 agent 知道整篇論文在做什麼、名詞怎麼叫、哪些事已經決定、哪些路走不通。claim、方法或設定改了就更新，再派下一個 agent。

## 3. 狀態

`state.json` 是唯一來源，只有主控寫。`agents` 每一項：

```json
{"id": "expA-2", "role": "exp-a", "layer": "2-research", "called_by": "l2",
 "state": "running", "calls": 1, "output": "2-research/experiments-A/expA-2/",
 "updated": "2026-12-20 14:02", "note": ""}
```

| 狀態 | 意思 |
|---|---|
| `waiting` | 已登記，還沒開始 |
| `running` | 工作中 |
| `paused` | 等衝突裁定，其他分支繼續 |
| `done` | agent 說做完了，還沒驗收 |
| `returned` | 驗收沒過，退回 |
| `accepted` | 驗收通過 |
| `blocked`／`failed` | 缺東西／做不到，`note` 寫原因 |

更新方式：`python scripts/state_update.py <專案> <目前 revision> <patch.json>`。Revision 不符就重讀再改。
Patch 會取代整個欄位，所以改 `agents` 時要送完整清單。

## 4. 衝突

1. 發現的 agent 送 `CONFLICT_REPORT`，附證據。不自己改說法。
2. 主控寫進 `claims.md` 的衝突表，交給下表的負責人：

   | 衝突 | 先交給 | 再交給 |
   |---|---|---|
   | 資料有錯 | Dataset Lead | L2 |
   | 實驗跟預期不符、推導卡住或有反例 | L2 | L1 |
   | 寫作時發現 claim 撐不住 | L1 | — |
   | 架構放不下、寫作關卡兩輪沒過 | L3 | L1 |
   | Critic 與工作 agent 意見不同（來回 2 輪後） | 工作 agent 的上一層 | 再上一層 |

3. 同一個衝突 3 輪沒有新證據，就交給更上一層裁定。最上層是 L1。**不停下來等使用者。**
4. 等待的分支標 `paused`，其他分支繼續。
5. 裁定後只重跑受影響的分支。L1 改了 claim，下一個關卡要讓使用者看到改了什麼。

## 5. 版本與 legacy

| 東西 | 版本寫法 |
|---|---|
| Claim | `C1@v2` |
| Code | 骨架版本＋外掛清單，例如 `v1 + [A3-lr-sched]`，再附 commit 或 hash |
| 資料 | release ID＋`manifest.json` 的 SHA256 |
| 一次 run | run ID＋config hash＋seed（`templates/run.json`） |

- 骨架、資料或共用設定改版時，主控把用到舊版的紀錄標成 `legacy`。
- `legacy` 的結果不能當最終證據。L2 核對過改動不影響它，才可以改回「有效」，並寫理由。
- 舊紀錄不刪。使用者的核准也綁版本；依賴的版本變了，那個關卡要重新確認。

## 6. 中斷後接續

比對 `state.json`、事件檔、通關紀錄、實際產物。沒有產物的 `running` 標待確認，先查有沒有在背景跑，再決定要不要重派。
本 skill 的 script 只管狀態與資料檢查，不會自己開 agent，也不是權限沙箱。
