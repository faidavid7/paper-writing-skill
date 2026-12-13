# Code 骨架：方法與判斷

## 介面先定好
model、data、eval、config、logging 五個介面先定，再填方法。實驗 agent 只透過這五個介面換東西。

- 資料介面只讀核准的 release。訓練迴圈裡不清洗、不切分、不 fit。
- 外掛用設定檔的名字切換（registry 或 dependency injection）。拿掉外掛，行為要回到骨架原樣。
- 設定、依賴版本、seed、code 版本、資料 manifest hash 每次 run 自動記下來。

## 最少要有的測試
- shape 與 dtype。
- 梯度方向：loss 在一個小 batch 上會下降，而且能 overfit。
- 公式對照：用手算的小例子核對每個核心公式。
- 同一個 seed 跑兩次結果相同；做不到時寫原因。
- 指標：用已知答案的假資料核對。

## 改 code 的方式
- 使用者已有的 code 優先沿用，在獨立 branch 或 worktree 改。
- 一次改動只做一件事，方便退回。
- 審查通過的是某一個 diff。再改就要重新審。

## 常見的錯
- 預設值藏在程式裡，設定檔看不到。
- Baseline 與本方法走不同的評估程式。
- `eval()`、`no_grad()`、normalization 的統計量用錯。
