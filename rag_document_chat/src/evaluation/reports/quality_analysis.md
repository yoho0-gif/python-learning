# RAG Quality Analysis

- 測試案例數：5

## 一、整體品質分析

| 評估指標 | 有效案例數 | 平均標準化分數 | 狀態 |
|---|---:|---:|---|
| 回答相關性 | 4 | 1.000 | 良好 |
| 回答忠實度 | 2 | 1.000 | 良好 |
| 檢索內容相關性 | 3 | 0.407 | 優先改善 |
| 引用有效性 | 4 | 0.000 | 優先改善 |

## 二、最需要改善的指標

- 最低分指標：引用有效性
- 平均分數：0.000
- 狀態：優先改善

## 三、個別案例診斷

### 案例 1

**問題：** 依照勞動基準法，一般勞工每日及每週的正常工作時間上限是多少？

**診斷：**
- 檢索內容相關性偏低，優先檢查文件切塊、Embedding 與 top_k。
- 回答可能沒有輸出引用標記，請檢查引用格式與來源 ID 傳遞。
- faithfulness 評估錯誤：503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}

### 案例 2

**問題：** 雇主要求勞工平日加班，延長工作時間在前2小時內及再延長2小時內，加班費應如何計算？

**診斷：**
- 檢索內容相關性偏低，優先檢查文件切塊、Embedding 與 top_k。
- 回答可能沒有輸出引用標記，請檢查引用格式與來源 ID 傳遞。
- faithfulness 評估錯誤：503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}

### 案例 3

**問題：** 一般勞工每7天應有幾天休息？例假與休息日有什麼差別？

**診斷：**
- 檢索內容相關性偏低，優先檢查文件切塊、Embedding 與 top_k。
- 回答可能沒有輸出引用標記，請檢查引用格式與來源 ID 傳遞。

### 案例 4

**問題：** 勞工在同一雇主處工作滿6個月但未滿1年，可以享有幾天特別休假？

**診斷：**
- 回答可能沒有輸出引用標記，請檢查引用格式與來源 ID 傳遞。
- context_relevance 評估錯誤：429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.6-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 22h26m50.881383296s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'location': 'global', 'model': 'gemini-3.6-flash'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '80810s'}]}}

### 案例 5

**問題：** 雇主因符合勞動基準法第11條所定事由終止勞動契約時，勞工已工作2年但未滿3年，應提前多久預告？若未依法預告，雇主應如何處理？

**診斷：**
- generation 評估錯誤：429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.6-flash, description: Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 22h26m50.308586578s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per day limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier', 'quotaDimensions': {'location': 'global', 'model': 'gemini-3.6-flash'}, 'quotaValue': '20'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '80810s'}]}}

## 四、改善建議

1. 若檢索相關性偏低：檢查文件切塊、Embedding、檢索排序與 top_k。
2. 若回答忠實度偏低：改善 RAG Prompt，限制回答只能使用檢索內容。
3. 若回答相關性偏低：檢查問題是否完整傳入生成器，並調整回答指示。
4. 若引用有效性偏低：統一來源 ID 格式，並要求生成答案附上引用標記。

> 注意：分析結果是初步診斷，不代表已經證明問題的根本原因。