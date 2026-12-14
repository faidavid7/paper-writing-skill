# 變更紀錄

## 2.3（2026-12-14）
- 新增潤稿 agent（`5-sentence/polish.md`）與方法檔 `references/polish-methods.md`。它在全文寫完後、品質關卡前，把各節修成一致的一篇。
- 新增 `scripts/check_polish.py`。比對潤稿前後的數字、公式、表格、引用；也列出變強的用詞與變少的限制。
- 階段多一個 `12-polish`。原本的 `12-quality`、`13-delivery` 改成 `13-quality`、`14-delivery`。進行中的專案要改 `state.json` 的 `stage`。
- 派工單附上 skill 資料夾的路徑。`brief.md` 沒填目標會議與語言時不能派工。
- 用一篇虛構短文試跑過潤稿 agent，照它回報的不清楚處補了說明。

## 2.2.1（2026-12-14）
- 寫作品質關卡的 7 項標準與門檻（每項 ≥7、總分 ≥56）由使用者確認。
- README 補上用 `git clone` 安裝與更新的指令。

## 2.2（2026-12-14）

Agent 拿到的資料變多：
- 新增 `scripts/dispatch.py`。它組出完整的派工 prompt，缺必讀檔或背景說明就報錯。
- 新增 `brief.md`：一頁論文摘要，每個工作 agent 都會看到。
- `common/role-index.json` 加上每個角色的方法檔與必讀輸入。審查角色標 `cold`，不給作者的想法。

方法加深（借鑑來源見 README）：
- 研究：新增 `references/idea-generation.md`。實驗設計改成從主表倒推，每個實驗一張卡，跑之前先寫成功與失敗代表什麼。加上評估誠信檢查、證明挑錯表、ablation 預測表。
- 畫圖：新增 `references/data-figures.md` 與 `scripts/paper_style.py`。概念圖加上「從文字抽元素」與「融合幾個抽象概念」的做法。
- 寫作：每一節的骨架、句子修改對照、頁數分配、證據缺口表、評分 6 分與 8 分的差別。
- 寫作關卡的數字核對改由一個新開的 agent 做，只看論文與原始結果檔。

## 2.1（2026-12-14）

修掉的問題：
- Windows（cp950）上 13 個測試有 2 個失敗；資料有中文欄位時 release 無法封存。所有讀寫改成 UTF-8。
- 子資料夾的檔名在 Windows 寫成反斜線，換系統就對不上。改成一律用 `/`。
- `4-section/` 兩個範本的表格欄數不符，無法顯示。
- `stage` 的值在文件與程式不一致。現在 `SKILL.md` §4 是唯一清單，拼錯會被擋下。
- 同一個審查者可以簽三份核准。現在三份要不同人。

補回 v2 遺失的內容：
- Agent 呼叫樹與每個角色的呼叫次數（README、`common/role-index.json`）。
- `status.md` 的每層 agent 數量。
- 衝突交給誰、五種裁定、派工單格式與範例、通關紀錄格式、三份整理的表格格式。
- 紀錄本的編號規則與 `legacy` 標記。
- 工具與備案對照表（`common/tools.md`）。

加強：
- 關卡沒通過、資料沒核准時，`state_update.py` 不讓階段往下。
- `references/` 全部改寫成可以照著用的判斷表。原本跟角色檔逐字重複的 16 段刪除。
- 六個資料 worker、Reader、三個整理 agent 各有自己的產出、完成條件與紅線。
- 寫作品質關卡加上文字檢查。7 項計分標準不變。
- 測試會檢查文件：角色表、階段、表格欄數、檔案引用。

## 2.0
- 重寫入口、共通規則、交接協議；保留舊角色路徑與研究順序。
- 擴充文獻、L1/L2、Theory、Code、Experiment、Ablation、L3/L4/L5、Critic、寫作品質與圖表；三個整理角色拆開。
- 新增 Dataset Lead 與六個可按需派發的資料角色，版本化 data release、資料卡、白話摘要、QA、禁止實驗 Agent 自行清洗。
- 資料資料類型規範含 tabular、robotics、時間序列、image/video、text、audio、graph、simulation；CSV 有本地實作，其他需 adapter。
- 新增主控 CAS 狀態更新、專案初始化、使用者狀態、CSV profile/prepare、release 驗證/封存、loader、模板及測試。
- 寫作 STE 由硬句長改成精確與可理解優先；對外維持六項研究理解格式，避免內部技術垃圾訊息。
- 依賴失效、審查批准、資料合法性和資源邊界明確化。不是實際任務執行引擎或 OS sandbox。
