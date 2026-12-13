# 交接格式

各層用檔案交接，不靠對話。路徑一律相對專案資料夾。

| 放哪裡 | 是什麼 | 誰寫 |
|---|---|---|
| `handoff/tasks/<task_id>.json` | 派工單（`templates/task.json`） | 派工的上層，主控登記 |
| `handoff/events/<event_id>.json` | 事件（`templates/event.json`） | 工作 agent，一件事一個檔 |
| `handoff/passports/<名稱>.md` | 通關紀錄 | 主控 |

## 事件

檔名用 `<日期時間>_<agent id>_<類型>.json`，寫完後不再改。主控處理完，把 ID 加進 `state.json` 的 `processed_events`。

| 類型 | 什麼時候送 |
|---|---|
| `ARTIFACT_READY` | 交件 |
| `TASK_REQUEST` | 請主控代開子 agent |
| `QUERY` | 問別的角色，例如請文獻 agent 補查 |
| `REVIEW_RESPONSE` | Critic 或 code reviewer 的結果 |
| `CHANGE_REQUEST` | 想改共用設定、骨架或 claim |
| `DATA_ISSUE` | 資料有問題 |
| `CONFLICT_REPORT` | claim 撐不住，或證據互相矛盾 |
| `DECISION` | 上層的裁定 |
| `INVALIDATION` | 某個版本失效，列出受影響的產物 |

`ARTIFACT_READY` 的 `summary` 要讓下一層不用猜就能開工，寫四件事：結論、還沒解決的事、critic 意見怎麼處理、下一層先讀哪個檔。

## 通關紀錄

每個階段完成、每個關卡通過都寫一份：

```text
名稱：<例如 gate-1>
時間：<YYYY-MM-DD HH:MM>
依據的版本：<claim、資料、code 版本與產物 hash>
誰簽核：<agent id，或「使用者」＋原話>
決定：通過 / 退回 / 修改後通過
沒做到的事與影響：<沒有寫「無」>
用了哪些替代工具：<沒有寫「無」>
什麼情況要重新確認：<例如 C1 改版>
```

使用者沒有回覆，就不能寫「使用者」簽核。
