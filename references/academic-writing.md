# 學術文字：方法與判斷

規則在 `5-sentence/style-en.md` 與 `style-zh.md`。它們改編自 ASD-STE100，不是正式認證。清楚與精確優先於句長。

## 寫的順序
1. 每段先寫一句主旨，列成清單。只讀這份清單，故事要完整。
2. 每段補上理由、證據、意義。
3. 改句子。
4. 唸一遍。停下來的地方就是讀者會卡住的地方。

## 段落
- 第一句講這段的結論，接著給理由、證據、意義。
- 一段講完一件事就換段。
- 每段第一句要接得上前一段。接不上時，先檢查順序，不要只加 However 或 Moreover。

## 讀者怎麼讀句子
句子的位置有意義。放對位置，比換漂亮的字有用。

| 原則 | 改之前 | 改之後 |
|---|---|---|
| 舊的在前，新的在後 | A reweighting step is what we add to this loss. | To this loss, we add a reweighting step. |
| 重點放句尾 | Accuracy rises by 8 points when labels are noisy. | When labels are noisy, accuracy rises by 8 points. |
| 主詞與動詞靠近 | The model, which we train for 200 epochs on noisy labels, converges. | The model converges after 200 epochs on noisy labels. |
| 動作用動詞 | We perform an evaluation of the method. | We evaluate the method. |
| this 後面接名詞 | This shows that … | This gap shows that … |
| 說清楚是哪個量 | Performance improves. | Test accuracy improves. |

## 動詞要配得上證據

| 證據 | 可以用 |
|---|---|
| 形式證明 | proves、guarantees |
| 測量到的結果 | shows、observes、achieves |
| 有限或間接的證據 | suggests、indicates |
| 還沒驗證 | may、we hypothesize |

有把握的地方直接說，不要每句都加 may。沒把握的地方只加一次，不要疊 may potentially suggest。
不用 unprecedented、superior、state-of-the-art，除非有完整的對照。

## 寫數字
- 附比較對象與單位：「82.1%，比 Co-teaching 高 7.9 個百分點」。
- 百分比與百分點分開。74 到 82 是 8 個百分點，約 11%。
- significant 只用在做過統計檢定的地方。

## 數學
- 公式前先說它要做什麼，公式後說關鍵的項代表什麼。
- 每個符號在第一次使用時定義。「for all」「there exists」不能省。
- 一個符號只有一個意思。句子不用符號開頭。
- 公式是句子的一部分，要有標點。

## 讀起來像 AI 寫的地方
看到就改：空泛的強調（crucial、notably、seamlessly）；每段結尾再總結一次；永遠三項並列；「not only … but also」；每句差不多長；能套到任何論文的句子。
改法是換成具體內容：哪個資料、哪個量、多少。沒有具體內容可換，就刪掉那句。

## 圖表 caption
第一句寫主要訊息。接著寫設定、單位、誤差的意思、幾個 seed。不讀內文也能懂。

## 交件前
- 縮寫、符號、術語跟 `brief.md` 的名詞表一致，跨節也一致。
- `\ref`、`\cite`、label 都能編譯。
- 不補寫 L4 沒給的結果、引用或資料描述。要點寫「缺證據」的地方，留 `TODO` 並回報，不要編一句填上。
