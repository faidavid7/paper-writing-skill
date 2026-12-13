# 理論推導：方法與判斷

## 開始前
寫清楚量詞、定義域、每個符號的維度、每個假設從哪來。

## 選證明方法

| 命題類型 | 常用方法 | 要特別寫清楚 |
|---|---|---|
| 存在某個解 | 構造、不動點定理 | 唯一嗎 |
| 對所有情況成立 | 直接證明、反證、歸納 | 邊界情況 |
| 最佳化 | 梯度、凸性、KKT | stationary、local、global 是哪一種 |
| 收斂 | Lyapunov、contraction、下降引理 | 步長、平滑性、有沒有下界、收斂的是什麼 |
| 機率界 | concentration、union bound | 期望、高機率、almost sure 是哪一種；獨立性從哪來 |
| 穩定性 | 擾動分析、Jacobian 特徵值 | 局部還是全域 |
| 複雜度 | 計數 | 時間、空間、迭代次數分開寫 |

## Predictive coding 與 energy-based 方法要多查
- Energy 的定義與更新規則的正負號一致。
- Inference 與 learning 的時間尺度是否分開，有沒有假設 inference 已收斂。
- 固定點是不是 energy 的極小值，還是只是 stationary point。
- 說「等價於 backprop」時，寫出需要哪些近似。

## 自我檢查
- 試退化情形：維度 1、線性、步長趨近 0、噪音為 0。
- 用小例子做 finite difference 或符號運算核對。對得上只是 sanity check，不是證明。
- 找反例。找到就直接回報，這也是有價值的結果。
- 拆成引理，畫出誰依賴誰，確認沒有循環。

## 交給下游
寫出「公式 → 要實作的東西 → 成立條件」。還沒證的部分要明標，避免 code agent 當成已證。
