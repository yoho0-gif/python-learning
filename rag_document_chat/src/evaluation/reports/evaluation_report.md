# RAG Evaluation Report

- 評估時間：2026-11-17 22:58:31
- 測試案例數：5

## 評估指標總覽

| 指標 | 有效案例數 | 平均分數 |
|---|---:|---:|
| 回答相關性 | 4 | 5.000 |
| 回答忠實度 | 2 | 1.000 |
| 檢索內容相關性 | 3 | 0.407 |
| 引用有效性（原始每題分數） | 4 | 0.000 |

## 引用品質統計

### 資料版本統計

- 新版資料案例數：0
- 舊版資料案例數：5
- 舊版成功重建案例數：4
- 舊版無法重建案例數：1
- 成功取得引用分析的案例數：4

### 新版資料引用統計

- 主張總數：0
- 有效引用：0
- 無效引用：0
- 缺少引用：0
- 引用有效率：N/A

### 舊版資料離線重建統計

- 主張總數：15
- 有效引用：0
- 無效引用：0
- 缺少引用：15
- 引用有效率：0.000

### 新舊資料合併統計

- 主張總數：15
- 有效引用：0
- 無效引用：0
- 缺少引用：15
- 合併引用有效率：0.000

> 注意：新版資料使用原始引用評估結果；舊版資料使用保存的答案與檢索來源進行離線重建。兩者的分析來源不同。

> 引用有效只代表引用 ID 存在於本次檢索結果，不代表來源內容一定支持該主張。缺少引用也不代表答案內容錯誤。

## 個別案例

### 案例 1

- 問題：依照勞動基準法，一般勞工每日及每週的正常工作時間上限是多少？
- 引用資料類型：舊資料離線重建
- 回答相關性：5.0
- 回答忠實度：N/A
- 檢索內容相關性：0.444
- 引用有效性（原始每題分數）：0.0

**引用評估明細**

- 主張總數：3
- 有效引用：0
- 無效引用：0
- 缺少引用：3

1. 主張：根據《勞動基準法》第 30 條第 1 項規定，一般勞工的正常工作時間上限為：
   - 狀態：missing
   - 引用 ID：無

2. 主張：* **每日**不得超過 **8 小時**
   - 狀態：missing
   - 引用 ID：無

3. 主張：* **每週**不得超過 **40 小時**
   - 狀態：missing
   - 引用 ID：無

- faithfulness 錯誤：503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}

### 案例 2

- 問題：雇主要求勞工平日加班，延長工作時間在前2小時內及再延長2小時內，加班費應如何計算？
- 引用資料類型：舊資料離線重建
- 回答相關性：5.0
- 回答忠實度：N/A
- 檢索內容相關性：0.444
- 引用有效性（原始每題分數）：0.0

**引用評估明細**

- 主張總數：3
- 有效引用：0
- 無效引用：0
- 缺少引用：3

1. 主張：根據《勞動基準法》第 24 條第 1 項規定，雇主於平日要求勞工延長工作時間（加班）時，加班費計算標準如下：
   - 狀態：missing
   - 引用 ID：無

2. 主張：1. **延長工作時間在 2 小時以內者**：按平日每小時工資額加給**三分之一以上**（即發給至少 $1 + \frac{1}{3}$ 倍工資）。
   - 狀態：missing
   - 引用 ID：無

3. 主張：2. **再延長工作時間在 2 小時以內者**：按平日每小時工資額加給**三分之二以上**（即發給至少 $1 + \frac{2}{3}$ 倍工資）。
   - 狀態：missing
   - 引用 ID：無

- faithfulness 錯誤：503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}

### 案例 3

- 問題：一般勞工每7天應有幾天休息？例假與休息日有什麼差別？
- 引用資料類型：舊資料離線重建
- 回答相關性：5.0
- 回答忠實度：1.0
- 檢索內容相關性：0.333
- 引用有效性（原始每題分數）：0.0

**引用評估明細**

- 主張總數：8
- 有效引用：0
- 無效引用：0
- 缺少引用：8

1. 主張：根據提供的文件內容回答如下：
   - 狀態：missing
   - 引用 ID：無

2. 主張：1. **每 7 天的休息天數：**
   - 狀態：missing
   - 引用 ID：無

3. 主張：一般勞工每 7 日中應有 **2 日** 的休息（其中 1 日為例假，1 日為休息日）。
   - 狀態：missing
   - 引用 ID：無

4. 主張：2. **例假與休息日的差別：**
   - 狀態：missing
   - 引用 ID：無

5. 主張：根據文件內容，兩者的主要差異在於**出勤彈性與調整限制**：
   - 狀態：missing
   - 引用 ID：無

6. 主張：* **休息日：** 雇主若使勞工於休息日工作，其工作時間必須計入延長工作時間（加班）總數中（天災、事變或突發事件除外）。
   - 狀態：missing
   - 引用 ID：無

7. 主張：* **例假：** 規定較為嚴格。
   - 狀態：missing
   - 引用 ID：無

8. 主張：只有經中央主管機關指定的行業，且經工會或勞資會議同意（僱用 30 人以上者需報備查）後，才得於每 7 日的週期內調整例假。
   - 狀態：missing
   - 引用 ID：無


### 案例 4

- 問題：勞工在同一雇主處工作滿6個月但未滿1年，可以享有幾天特別休假？
- 引用資料類型：舊資料離線重建
- 回答相關性：5.0
- 回答忠實度：1.0
- 檢索內容相關性：N/A
- 引用有效性（原始每題分數）：0.0

**引用評估明細**

- 主張總數：1
- 有效引用：0
- 無效引用：0
- 缺少引用：1

1. 主張：根據《勞動基準法》第 38 條規定，勞工在同一雇主或事業單位繼續工作滿 **六個月以上一年未滿者**，應給予 **3 日** 的特別休假。
   - 狀態：missing
   - 引用 ID：無

- context_relevance 錯誤：429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.6-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 22h26m50.881383296s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'location': 'global', 'model': 'gemini-3.6-flash'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '80810s'}]}}

### 案例 5

- 問題：雇主因符合勞動基準法第11條所定事由終止勞動契約時，勞工已工作2年但未滿3年，應提前多久預告？若未依法預告，雇主應如何處理？
- 引用資料類型：舊資料缺少必要欄位，無法重建
- 回答相關性：N/A
- 回答忠實度：N/A
- 檢索內容相關性：N/A
- 引用有效性（原始每題分數）：N/A

此案例沒有足夠資料進行引用分析。

- generation 錯誤：429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.6-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 22h26m50.308586578s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'location': 'global', 'model': 'gemini-3.6-flash'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '80810s'}]}}
