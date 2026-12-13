# 舊專案升級

先備份專案資料夾。不要用空白範本覆蓋舊紀錄，不要補造 hash 或核准。

## 2.0 → 2.1
1. `state.json` 的 `stage` 改成 `SKILL.md` §4 的值：`0-literature`→`1-literature`，`1-paper`→`2-claim`，`2-research`→目前真正在做的階段，`3-structure`→`8-structure`。
2. `checkpoints` 的值只能是 `pending`、`approved`、`returned`。`accepted`、`passed` 改成 `approved`。
3. `dataset.status` 的 `ready` 改成 `approved`，`profiling` 改成 `preparing`。
4. 紀錄本標 `stale` 的改成 `legacy`。
5. `user/update.md` 不再使用，內容搬到 `state.json` 的 `user_update`。

## 1.x → 2.1
1. 用 `init_project.py` 建新專案，再把舊產物複製過去。舊專案留著唯讀。
2. 舊的 `claims.md` 加上版本（`C1@v1`）與範圍、推翻條件兩欄。
3. 舊紀錄補上資料版本。查不到就寫「不明」，不能當最終證據，要由 L2 決定重跑或接受並寫理由。
4. 舊資料沒有切分、配方或 hash 時，請 Dataset Lead 驗證後發新的 release。
5. 舊的 `checkpoint-1.md`、`checkpoint-2.md` 搬到 `user/gate-1.md`、`gate-2.md`。依據的版本變了，就要使用者重新確認。
