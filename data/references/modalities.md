# 按資料類型選 adapter（不是通用 CSV 腳本的功能）
| 類型 | 必檢查 | 預處理與 split |
|---|---|---|
| Tabular | 欄位、單位、missing、categorical、label | train-fit imputation/scale/encode；group/time 視情境 |
| Robotics / imitation learning | episode/task/scene/robot ID、observation/action 對齊、控制頻率、座標 frame、done/timeout、成功標籤、camera timestamp、action bounds | 以 episode/scene 切分；固定視窗只用過去、padding/mask；action normalization train-only；重播少量軌跡核對；保持官方 benchmark 指標與環境版本 |
| Time series | sampling rate、gap、timezone、window overlap、drift、missing | chronological split/gap，train fit、無未來 interpolation；明確 horizon |
| Image / video | 尺寸、通道、EXIF、損壞、near-duplicate、來源與標註 | group by source/patient/video，train-only augmentation，固定 resize/crop 設定及 normalization，video 不跨 clip/episode |
| Text / LLM | encoding、語言、PII、license、token count、near-duplicate、benchmark contamination | document/source split，明確 tokenizer 版本，train-only 新詞表；保留測試 benchmark，去重政策核准 |
| Audio | rate、channel、clipping、speaker/session、transcript alignment | speaker/group split、固定 resampling，train augmentation，mask |
| Graph | node/edge identity、time、target edges、transductive vs inductive | 按預測任務隔離節點/邊；禁止從未來/target adjacency 洩漏 |
| Simulation / RL | environment version、seed、state/action/reward、termination/truncation、offline policy distribution | 固定 environment/seed protocol；trajectory split；訓練與 evaluation 隔離 |
使用者已有 loader/benchmark 時優先封裝、不重寫。每個 adapter 需明確輸入輸出、測試、manifest、recipe 與可重現命令。缺環境或授權時如實 blocked，不宣稱支援已實測。

Robotics 深度工作流：`data/references/robotics.md`。
