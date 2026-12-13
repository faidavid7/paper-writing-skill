# Robotics / imitation learning 資料深度指南
適用於 behavior cloning、offline RL、diffusion policy 等。先查官方 benchmark protocol 與環境版本；不要用通用 CSV 代替 trajectory adapter。

## 建資料契約
| 實體 | 最低資料 | 風險 |
|---|---|---|
| episode | episode ID、task、scene、robot、成功/終止/timeout、長度、來源 | 相鄰幀不是獨立樣本；同 episode 不跨 split |
| observation | timestamp、camera/proprioception/state、dtype、shape、frame、missing mask | observation 與 action 錯位、未來資訊、不同座標 |
| action | timestamp、控制模式（position/velocity/delta）、dim、unit、bounds、control rate | 單位與相對/絕對座標混淆 |
| environment | simulator/robot version、reset seed、task condition、metric | 不同任務難度或終止定義不可直接比 |
每個欄位描述可取得時刻與真實使用情境。訓練窗口只用當下及過去 observation；若預測 action chunk，定義 horizon、stride、padding 與 mask，不得讓測試目標進入模型輸入。

## 對齊與品質
先驗 frame monotonicity、timestamp gap、掉幀與 sensor rate；確認控制器 action 與執行時間。若對齊方式不確定，抽取少量 train episodes 可視化/replay，附時間偏差統計；不能用未來 frame 補過去 observation。確認座標、角度、四元數順序、action bounds、clip rate、終止與 timeout 的語義。保留正常失敗 episode，除非任務定義明確要求只學 demonstrations 且 L2 核准。去除損壞 episode 需列原因、task/scene 分布變化及剩餘覆蓋。

## 切分與轉換
官方 split 優先。新任務/新場景泛化需按 task/scene 分組，不是 random frame split。相似 demo 可能來自同一錄製，建立 source group。明定 ID manifest，檢查 train/val/test group 不交疊；若官方 protocol 允許已知 task，清楚解釋。訓練集估計 state/action normalization，凍結並保存 inverse transform，evaluation 正確還原 action scale。影像 resize/crop、frame stacking、action chunk、padding、augmentation 統一版本；隨機 augmentation 只用 train。loader 輸出 observation [B,T,...]、action [B,H,A]、mask、episode ID（shape 依實際契約）；驗 batch shape、mask、padding、time alignment 和 dtype。

## EDA 及對照
按 task 報 episode 長度、控制頻率、有效 action 範圍、成功/失敗比例、缺幀率、樣本/群組覆蓋、action distribution。連續多峰行為要在條件相近的 observation 下檢查，不將混合任務的邊際分布當多峰機制證據。必要時畫 train trajectories、action histogram、task counts、時間對齊圖；不將概念示意當實測。有效樣本數不能把同一 episode 的每幀當獨立 seed。

## 給研究 Agent 的資料介面
交 release ID、benchmark/version、task list、split IDs、observation/action shape 和 dtype、normalization/inverse API、batch loader、evaluation protocol 與限制。正式評估環境 seeds、rollouts、success metric 定義及 timeout 固定。方法 A/B 不再重新處理資料；資料問題由 Dataset Lead 修復並發新版。
