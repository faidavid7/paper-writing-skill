# code/

| 資料夾 | 誰能寫 | 內容 |
|---|---|---|
| `skeleton/` | 只有高層 code agent | 主骨架 |
| `plugins/` | 實驗 A、實驗 B（含自動調參迴圈） | 外掛，每個外掛一個資料夾或檔案 |

- 外掛命名：`<紀錄本編號或 agent id>-<短描述>`，例如 `A3-lr-sched`、`B2-no-attn`。
- Code 版本 = 骨架版本＋這次用到的外掛清單，例如 `v1 + [A3-lr-sched]`。
- 每個改動都要通過 code review 才能用來跑正式實驗。
