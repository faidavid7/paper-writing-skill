# Data quality 與 Cleaning 方法庫
| 問題 | 判斷方式 | 可選處理 | 研究風險 |
|---|---|---|---|
| schema/型別 | 對照來源、欄位字典、dtype、單位 | 確定性解析、轉換、保留錯誤碼 | 不能將 parse error 當作正常缺失 |
| missing | 分欄/群組/時間統計；區分真缺失、未量測、不適用 | 保留 mask、train 中位數/眾數、模型原生處理、排除有明確理由的樣本 | MCAR/MAR/MNAR 不可憑圖判定；標籤缺失不直接 impute |
| duplicate | stable ID、原始與規範化 hash、近似重複、跨來源與 group | 確認真重複後 quarantine；同源 repeated measures 保留並 group split | 不可把自然重複誤刪；跨 split 近似重複會洩漏 |
| outlier | 合法物理範圍、感測器限制、train robust statistics、域知識 | 確認錯誤才修/排除；真極端值保留或 robust estimator | 不為提升主模型分數刪值 |
| label noise | 標籤規則、annotator agreement、抽查與版本 | 修正可驗證錯誤、保留不確定標籤/soft labels | 不用主模型預測當真值；更改政策須 L2 |
| consistency | timestamp、timezone、frame alignment、entity/foreign key、unit | 固定轉換、同步誤差門檻、缺幀 mask | 不能使用 future signal 或錯位 action |
| imbalance | train 分布、群組覆蓋與樣本權重 | class weights、train-only sampling、報告分群 metric | test 不重採樣成好看的比例 |
| privacy | 授權、PII、敏感欄與 metadata | 最小必要資料、脫敏/隔離、合法保存期 | 不把個資放 log 或 user report |
每一列異常記「觀察→證據→政策→處置→影響→驗證」，保留樣本 ID、原因、計數及必要的資料血緣。所有 fit 參數、欄位順序與程式版本都記錄。若多種政策皆合理，做 train/validation sensitivity comparison，正式政策先凍結，不看 test 成績選。
