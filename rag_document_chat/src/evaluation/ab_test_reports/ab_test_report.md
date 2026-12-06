# RAG Retrieval A/B Testing Report

Generated: 2026-11-30T07:49:31
Total test cases: 5

## 1. Experiment Summary

| Metric | A: Top 3 | B: Top 5 |
|---|---:|---:|
| Hit Rate | 100.00% | 100.00% |
| MRR | 1.000 | 1.000 |
| Average Retrieved Chunks | 3.000 | 5.000 |
| Average Precision@K | 33.33% | 20.00% |
| Average Duplicate Rate | 0.00% | 0.00% |

## 2. Source Distribution

### Group A: Top 3

| Source | Retrieved Chunks | Average Ratio |
|---|---:|---:|
| Labor_Standards_Act.pdf | 14 | 93.33% |
| Labor_Retirement_Pensions_Act.pdf | 1 | 6.67% |

### Group B: Top 5

| Source | Retrieved Chunks | Average Ratio |
|---|---:|---:|
| Labor_Standards_Act.pdf | 23 | 92.00% |
| Labor_Retirement_Pensions_Act.pdf | 2 | 8.00% |

## 3. Per Question Results

### Group A: Top 3

**Question:** 依照勞動基準法，一般勞工每日及每週的正常工作時間上限是多少？

- Target: 第30條
- Hit: True
- First Relevant Rank: 1
- MRR: 1.000
- Precision@K: 33.33%
- Relevant Chunks: 1
- Retrieved Chunks: 3
- Duplicate Count: 0
- Duplicate Rate: 0.00%

**Source Distribution:**

- Labor_Standards_Act.pdf: 3 (100.00%)

**Retrieved Chunks:**

- Rank 1: Labor_Standards_Act.pdf / 第 30 條
- Rank 2: Labor_Standards_Act.pdf / 第 47 條
- Rank 3: Labor_Standards_Act.pdf / Chunk 1

**Question:** 雇主要求勞工平日加班，延長工作時間在前2小時內及再延長2小時內，加班費應如何計算？

- Target: 第24條
- Hit: True
- First Relevant Rank: 1
- MRR: 1.000
- Precision@K: 33.33%
- Relevant Chunks: 1
- Retrieved Chunks: 3
- Duplicate Count: 0
- Duplicate Rate: 0.00%

**Source Distribution:**

- Labor_Standards_Act.pdf: 3 (100.00%)

**Retrieved Chunks:**

- Rank 1: Labor_Standards_Act.pdf / 第 24 條
- Rank 2: Labor_Standards_Act.pdf / 第 32 條
- Rank 3: Labor_Standards_Act.pdf / 第 30 條

**Question:** 一般勞工每7天應有幾天休息？例假與休息日有什麼差別？

- Target: 第36條
- Hit: True
- First Relevant Rank: 1
- MRR: 1.000
- Precision@K: 33.33%
- Relevant Chunks: 1
- Retrieved Chunks: 3
- Duplicate Count: 0
- Duplicate Rate: 0.00%

**Source Distribution:**

- Labor_Standards_Act.pdf: 3 (100.00%)

**Retrieved Chunks:**

- Rank 1: Labor_Standards_Act.pdf / 第 36 條
- Rank 2: Labor_Standards_Act.pdf / 第三十六條
- Rank 3: Labor_Standards_Act.pdf / 第 35 條

**Question:** 勞工在同一雇主處工作滿6個月但未滿1年，可以享有幾天特別休假？

- Target: 第38條
- Hit: True
- First Relevant Rank: 1
- MRR: 1.000
- Precision@K: 33.33%
- Relevant Chunks: 1
- Retrieved Chunks: 3
- Duplicate Count: 0
- Duplicate Rate: 0.00%

**Source Distribution:**

- Labor_Standards_Act.pdf: 2 (66.67%)
- Labor_Retirement_Pensions_Act.pdf: 1 (33.33%)

**Retrieved Chunks:**

- Rank 1: Labor_Standards_Act.pdf / 第 38 條
- Rank 2: Labor_Standards_Act.pdf / 第三十六條
- Rank 3: Labor_Retirement_Pensions_Act.pdf / 第十三條

**Question:** 雇主因符合勞動基準法第11條所定事由終止勞動契約時，勞工已工作2年但未滿3年，應提前多久預告？若未依法預告，雇主應如何處理？

- Target: 第16條
- Hit: True
- First Relevant Rank: 1
- MRR: 1.000
- Precision@K: 33.33%
- Relevant Chunks: 1
- Retrieved Chunks: 3
- Duplicate Count: 0
- Duplicate Rate: 0.00%

**Source Distribution:**

- Labor_Standards_Act.pdf: 3 (100.00%)

**Retrieved Chunks:**

- Rank 1: Labor_Standards_Act.pdf / 第 16 條
- Rank 2: Labor_Standards_Act.pdf / 第 11 條
- Rank 3: Labor_Standards_Act.pdf / 第 15 條

### Group B: Top 5

**Question:** 依照勞動基準法，一般勞工每日及每週的正常工作時間上限是多少？

- Target: 第30條
- Hit: True
- First Relevant Rank: 1
- MRR: 1.000
- Precision@K: 20.00%
- Relevant Chunks: 1
- Retrieved Chunks: 5
- Duplicate Count: 0
- Duplicate Rate: 0.00%

**Source Distribution:**

- Labor_Standards_Act.pdf: 5 (100.00%)

**Retrieved Chunks:**

- Rank 1: Labor_Standards_Act.pdf / 第 30 條
- Rank 2: Labor_Standards_Act.pdf / 第 47 條
- Rank 3: Labor_Standards_Act.pdf / Chunk 1
- Rank 4: Labor_Standards_Act.pdf / 第 32 條
- Rank 5: Labor_Standards_Act.pdf / 第 36 條

**Question:** 雇主要求勞工平日加班，延長工作時間在前2小時內及再延長2小時內，加班費應如何計算？

- Target: 第24條
- Hit: True
- First Relevant Rank: 1
- MRR: 1.000
- Precision@K: 20.00%
- Relevant Chunks: 1
- Retrieved Chunks: 5
- Duplicate Count: 0
- Duplicate Rate: 0.00%

**Source Distribution:**

- Labor_Standards_Act.pdf: 5 (100.00%)

**Retrieved Chunks:**

- Rank 1: Labor_Standards_Act.pdf / 第 24 條
- Rank 2: Labor_Standards_Act.pdf / 第 32 條
- Rank 3: Labor_Standards_Act.pdf / 第 30 條
- Rank 4: Labor_Standards_Act.pdf / 第三十六條
- Rank 5: Labor_Standards_Act.pdf / 第 42 條

**Question:** 一般勞工每7天應有幾天休息？例假與休息日有什麼差別？

- Target: 第36條
- Hit: True
- First Relevant Rank: 1
- MRR: 1.000
- Precision@K: 20.00%
- Relevant Chunks: 1
- Retrieved Chunks: 5
- Duplicate Count: 0
- Duplicate Rate: 0.00%

**Source Distribution:**

- Labor_Standards_Act.pdf: 5 (100.00%)

**Retrieved Chunks:**

- Rank 1: Labor_Standards_Act.pdf / 第 36 條
- Rank 2: Labor_Standards_Act.pdf / 第三十六條
- Rank 3: Labor_Standards_Act.pdf / 第 35 條
- Rank 4: Labor_Standards_Act.pdf / 第 34 條
- Rank 5: Labor_Standards_Act.pdf / 第 37 條

**Question:** 勞工在同一雇主處工作滿6個月但未滿1年，可以享有幾天特別休假？

- Target: 第38條
- Hit: True
- First Relevant Rank: 1
- MRR: 1.000
- Precision@K: 20.00%
- Relevant Chunks: 1
- Retrieved Chunks: 5
- Duplicate Count: 0
- Duplicate Rate: 0.00%

**Source Distribution:**

- Labor_Standards_Act.pdf: 4 (80.00%)
- Labor_Retirement_Pensions_Act.pdf: 1 (20.00%)

**Retrieved Chunks:**

- Rank 1: Labor_Standards_Act.pdf / 第 38 條
- Rank 2: Labor_Standards_Act.pdf / 第三十六條
- Rank 3: Labor_Retirement_Pensions_Act.pdf / 第十三條
- Rank 4: Labor_Standards_Act.pdf / 第 36 條
- Rank 5: Labor_Standards_Act.pdf / 第 16 條

**Question:** 雇主因符合勞動基準法第11條所定事由終止勞動契約時，勞工已工作2年但未滿3年，應提前多久預告？若未依法預告，雇主應如何處理？

- Target: 第16條
- Hit: True
- First Relevant Rank: 1
- MRR: 1.000
- Precision@K: 20.00%
- Relevant Chunks: 1
- Retrieved Chunks: 5
- Duplicate Count: 0
- Duplicate Rate: 0.00%

**Source Distribution:**

- Labor_Standards_Act.pdf: 4 (80.00%)
- Labor_Retirement_Pensions_Act.pdf: 1 (20.00%)

**Retrieved Chunks:**

- Rank 1: Labor_Standards_Act.pdf / 第 16 條
- Rank 2: Labor_Standards_Act.pdf / 第 11 條
- Rank 3: Labor_Standards_Act.pdf / 第 15 條
- Rank 4: Labor_Standards_Act.pdf / 第 12 條
- Rank 5: Labor_Retirement_Pensions_Act.pdf / 第十三條

## 4. Conclusion

- Top 3 Hit Rate: 100.00%
- Top 5 Hit Rate: 100.00%
- Top 3 Precision@K: 33.33%
- Top 5 Precision@K: 20.00%

**Observation:** Top 3 achieved the same Hit Rate with higher Precision@K in this test dataset.

Note: Results are based on the current test dataset. More test cases are needed before generalizing the conclusion.