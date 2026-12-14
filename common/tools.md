# 工具對照（主控開工時讀）

有 `common/tools.local.md` 時先讀它。那是這台機器的版本，跟本檔衝突時以它為準。沒有時用本檔。
工具是建議，可以換更好的。要安裝新工具、要 API key、要付費時，先問使用者。用了替代做法就寫進通關紀錄。

| 能力（誰用） | 常見的工具 | 沒有時 |
|---|---|---|
| 搜 paper（文獻） | OpenAlex、Semantic Scholar、arXiv 的搜尋工具 | 直接呼叫 OpenAlex API |
| 引用圖往前往後找（文獻） | Litmaps、Semantic Scholar | OpenAlex 的 `referenced_works` 與 `cites:` |
| 對文獻庫提問（文獻、L1–L4） | PaperQA2 | 讀全文回答，每句附文獻 id |
| 讀 PDF（Reader） | MarkItDown 等 PDF 轉文字工具 | 公式與圖看原頁面 |
| 核對引用（文獻、寫作關卡） | 引用核查 agent | 逐篇搜尋，再讀原文段落 |
| 寫證明、重推公式（理論） | 數學證明 agent | 照理論說明檔的格式自己寫 |
| 自動調參迴圈（實驗 A） | 照實驗 A 說明檔的迴圈做 | 手動做同樣的迴圈 |
| 遠端機器與 GPU（實驗 A、B） | 先讀使用者的機器規則 | 停下來問主控 |
| 概念圖（概念圖 agent） | draw.io、mermaid、TikZ | 其他能輸出 SVG/PDF 的程式 |
| 架構簡報（簡報 agent） | 使用者自己風格的簡報 skill | 一般 pptx 工具 |
| 潤稿與重畫圖（潤稿 agent） | 潤稿 skill、LaTeX 編譯器 | 照潤稿說明檔做 |
| 檢查渲染（圖、簡報、PDF） | 逐頁轉成圖片看 | 標「未驗證」 |
| 跨模型打分（寫作關卡） | 另一家的 model CLI | 新開一個沒有記憶的 agent |

外送限制：
- 含病人資料、IRB 資料或未授權資料時，**任何內容都不給**外部服務。跨模型打分改用新開的 agent。
- 不把 token、密碼、主機位址寫進任何產物。

判斷型角色用較強的 model：L1、L2、理論、高層 code、兩種 critic、code review、L3、潤稿、寫作品質關卡。
檢索與整理型角色用一般 model：Reader、三個整理 agent、資料 worker、L5。其他照任務難度選。
