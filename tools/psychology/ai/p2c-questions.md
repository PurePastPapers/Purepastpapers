# AQA A-level Psychology (7182): Paper 2 Section C Research Methods AI-written practice questions (Version 1.4, June 2027)

36 standalone AI-written practice questions covering **all 34 Research Methods specification leaves** (`4.2.3_b1..b6`, `4.2.3.1_b1..b17`, `4.2.3.2_b1..b8`, `4.2.3.3_b1..b3`) under **Version 1.4 (first teaching September 2025, first A-level exams June 2027)**. Every mathematical value, Sign test, critical value, and stratified calculation is verified in `tools/psychology/ai/verify_math.mjs`. Zero removed Version 1.4 content and zero raw LaTeX delimiters.

Every question is **AI-written practice material. Not an official AQA question.**

**Repeat check:** Checked against all 24 A-level 7182 packs and all 11 AS 7181 packs in `data/packs/psychology/`. Real papers not checked: (a) AS June 2016, June 2017–2019 (A-level and AS), AS Nov 2021 (not in the site's bank); (b) AS June 2025 Paper 2 (mark scheme published without QP); (c) June 2026 (locked on Centre Services as at Dec 2026). None of these 36 questions repeats a real paper's spec point, mark tariff, scenario, and angle. Closely adjacent real questions (generated mechanically from pack JSONs):

- **`4.2.3.1_b1`:** AQA_7181_2023_JUNE_02 Q9 (2m)
- **`4.2.3.1_b10`:** AQA_7181_2020_NOVEMBER_02 Q14 (2m); AQA_7181_2023_JUNE_01 Q3.3 (4m); AQA_7181_2025_JUNE_01 Q12 (4m); AQA_7182_2020_NOVEMBER_03 Q17 (2m); AQA_7182_2021_NOVEMBER_02 Q15 (2m); AQA_7182_2023_JUNE_03 Q18 (4m)
- **`4.2.3.1_b11`:** AQA_7181_2020_NOVEMBER_01 Q3.1 (4m); AQA_7181_2020_NOVEMBER_02 Q18 (4m); AQA_7181_2022_JUNE_02 Q11.3 (3m); AQA_7181_2024_JUNE_01 Q2 (4m); AQA_7181_2024_JUNE_02 Q17 (3m); AQA_7181_2025_JUNE_01 Q2 (2m); AQA_7181_SAMPLE_02 Q12.10 (6m); AQA_7182_2020_NOVEMBER_02 Q25 (12m x-over); AQA_7182_2021_NOVEMBER_02 Q14 (2m); AQA_7182_2023_JUNE_02 Q24 (6m); AQA_7182_2024_JUNE_01 Q1 (4m); AQA_7182_2024_JUNE_02 Q9 (2m); AQA_7182_2024_JUNE_02 Q17 (4m); AQA_7182_2025_JUNE_02 Q20 (12m); AQA_7182_SAMPLE2_02 Q21 (9m); AQA_7182_SAMPLE_01 Q15.2 (2m); AQA_7182_SAMPLE_02 Q24 (12m)
- **`4.2.3.1_b12`:** AQA_7181_2023_JUNE_02 Q6.3 (4m); AQA_7182_2023_JUNE_02 Q23 (2m); AQA_7182_SAMPLE_02 Q23 (2m)
- **`4.2.3.1_b13`:** AQA_7182_2022_JUNE_02 Q17 (3m); AQA_7182_2025_JUNE_02 Q18 (4m); AQA_7182_SAMPLE2_01 Q16 (5m)
- **`4.2.3.1_b14`:** AQA_7182_2020_NOVEMBER_02 Q25 (12m x-over); AQA_7182_2022_JUNE_02 Q14 (4m); AQA_7182_2023_JUNE_01 Q15 (4m); AQA_7182_2023_JUNE_03 Q17 (4m x-over); AQA_7182_2024_JUNE_02 Q13 (4m); AQA_7182_2025_JUNE_01 Q14 (2m); AQA_7182_2025_JUNE_01 Q15 (2m); AQA_7182_SAMPLE2_02 Q13 (6m); AQA_7182_SAMPLE_01 Q15.3 (4m); AQA_7182_SAMPLE_02 Q24 (12m)
- **`4.2.3.1_b15`:** AQA_7182_2021_NOVEMBER_01 Q4 (4m); AQA_7182_2021_NOVEMBER_02 Q2 (2m); AQA_7182_2021_NOVEMBER_03 Q3 (4m); AQA_7182_2022_JUNE_02 Q16 (2m); AQA_7182_2023_JUNE_02 Q13 (4m); AQA_7182_2023_JUNE_03 Q17 (4m x-over); AQA_7182_SAMPLE_02 Q22 (2m); AQA_7182_SAMPLE_03 Q6.2 (4m)
- **`4.2.3.1_b16`:** AQA_7182_2020_NOVEMBER_01 Q3 (3m); AQA_7182_2021_NOVEMBER_02 Q25 (8m); AQA_7182_2025_JUNE_02 Q19 (4m); AQA_7182_SAMPLE2_02 Q20 (2m)
- **`4.2.3.1_b17`:** AQA_7182_2020_NOVEMBER_02 Q12 (1m); AQA_7182_2022_JUNE_02 Q18 (3m); AQA_7182_2024_JUNE_03 Q20 (1m); AQA_7182_2024_JUNE_03 Q43 (3m)
- **`4.2.3.1_b2`:** AQA_7181_2020_NOVEMBER_02 Q12 (2m); AQA_7181_2022_JUNE_02 Q10.1 (3m); AQA_7181_2023_JUNE_02 Q13 (2m); AQA_7181_2023_JUNE_02 Q14 (3m); AQA_7181_2024_JUNE_02 Q12 (3m); AQA_7181_SAMPLE_02 Q12.4 (3m); AQA_7182_2020_NOVEMBER_02 Q18 (1m); AQA_7182_2020_NOVEMBER_02 Q19 (3m); AQA_7182_2021_NOVEMBER_02 Q10 (3m); AQA_7182_2021_NOVEMBER_03 Q30 (1m); AQA_7182_2023_JUNE_02 Q10 (1m); AQA_7182_2025_JUNE_02 Q9 (2m); AQA_7182_2025_JUNE_02 Q10 (3m); AQA_7182_SAMPLE2_02 Q9 (2m); AQA_7182_SAMPLE2_02 Q10 (3m); AQA_7182_SAMPLE_02 Q13 (3m)
- **`4.2.3.1_b3`:** AQA_7181_2020_NOVEMBER_01 Q3.2 (2m); AQA_7181_2022_JUNE_02 Q10.2 (1m); AQA_7181_2023_JUNE_01 Q3.2 (4m); AQA_7181_2023_JUNE_02 Q16 (3m); AQA_7181_2023_JUNE_02 Q17 (2m); AQA_7181_2024_JUNE_01 Q4 (2m); AQA_7181_2024_JUNE_01 Q10 (4m); AQA_7181_2024_JUNE_02 Q14 (2m); AQA_7181_2024_JUNE_02 Q15 (1m); AQA_7181_2024_JUNE_02 Q16 (2m); AQA_7182_2020_NOVEMBER_02 Q17 (2m); AQA_7182_2021_NOVEMBER_02 Q11 (1m); AQA_7182_2021_NOVEMBER_02 Q12 (4m); AQA_7182_2021_NOVEMBER_02 Q19 (3m); AQA_7182_2023_JUNE_02 Q20 (4m); AQA_7182_2024_JUNE_02 Q20 (4m); AQA_7182_2025_JUNE_02 Q11 (1m); AQA_7182_2025_JUNE_02 Q12 (4m); AQA_7182_SAMPLE_02 Q15 (2m); AQA_7182_SAMPLE_02 Q16 (3m)
- **`4.2.3.1_b4`:** AQA_7181_2023_JUNE_02 Q12 (2m); AQA_7182_2024_JUNE_02 Q19 (4m)
- **`4.2.3.1_b5`:** AQA_7181_2020_NOVEMBER_01 Q5.3 (2m); AQA_7181_2020_NOVEMBER_02 Q4.3 (2m); AQA_7181_2022_JUNE_01 Q7.1 (2m); AQA_7181_2022_JUNE_02 Q11.4 (6m); AQA_7181_2024_JUNE_01 Q12 (2m); AQA_7181_2025_JUNE_01 Q11 (3m); AQA_7181_SAMPLE_01 Q6.2 (4m); AQA_7181_SAMPLE_02 Q12.1 (3m); AQA_7181_SAMPLE_02 Q12.2 (2m); AQA_7181_SAMPLE_02 Q12.8 (3m); AQA_7182_2020_NOVEMBER_01 Q6 (1m); AQA_7182_2020_NOVEMBER_02 Q23 (4m); AQA_7182_2020_NOVEMBER_02 Q24 (2m x-over); AQA_7182_2022_JUNE_02 Q19 (12m); AQA_7182_2023_JUNE_02 Q11 (2m); AQA_7182_2023_JUNE_03 Q33 (4m); AQA_7182_2025_JUNE_02 Q17 (2m); AQA_7182_SAMPLE2_02 Q8 (4m); AQA_7182_SAMPLE_02 Q17 (4m)
- **`4.2.3.1_b6`:** AQA_7181_2020_NOVEMBER_02 Q13 (2m); AQA_7181_2020_NOVEMBER_02 Q19 (4m); AQA_7181_2024_JUNE_02 Q19 (6m); AQA_7181_SAMPLE_01 Q10.2 (4m); AQA_7182_2020_NOVEMBER_02 Q25 (12m); AQA_7182_2021_NOVEMBER_03 Q2 (4m); AQA_7182_2021_NOVEMBER_03 Q3 (4m); AQA_7182_2022_JUNE_02 Q11 (4m); AQA_7182_2022_JUNE_02 Q12 (4m); AQA_7182_2022_JUNE_02 Q13 (4m); AQA_7182_SAMPLE_01 Q9 (2m); AQA_7182_SAMPLE_02 Q24 (12m)
- **`4.2.3.1_b7`:** AQA_7181_2020_NOVEMBER_02 Q16 (2m); AQA_7181_2024_JUNE_01 Q11 (2m); AQA_7181_2024_JUNE_02 Q13 (1m); AQA_7182_2021_NOVEMBER_02 Q15 (2m x-over); AQA_7182_2021_NOVEMBER_02 Q16 (2m); AQA_7182_2024_JUNE_02 Q15 (2m); AQA_7182_2024_JUNE_03 Q44 (2m)
- **`4.2.3.1_b8`:** AQA_7181_2020_NOVEMBER_02 Q19 (4m); AQA_7181_2022_JUNE_01 Q7.2 (2m); AQA_7181_2023_JUNE_02 Q15 (3m); AQA_7181_2024_JUNE_02 Q19 (6m); AQA_7182_2020_NOVEMBER_02 Q19 (3m x-over); AQA_7182_2020_NOVEMBER_02 Q24 (2m); AQA_7182_2021_NOVEMBER_02 Q10 (3m x-over); AQA_7182_2021_NOVEMBER_02 Q17 (4m); AQA_7182_2021_NOVEMBER_03 Q30 (1m); AQA_7182_2022_JUNE_02 Q19 (12m); AQA_7182_2023_JUNE_02 Q21 (4m); AQA_7182_SAMPLE_02 Q12 (2m); AQA_7182_SAMPLE_02 Q14 (3m)
- **`4.2.3.1_b9`:** AQA_7181_2023_JUNE_02 Q15 (3m); AQA_7181_SAMPLE_02 Q12.3 (2m); AQA_7182_2021_NOVEMBER_02 Q17 (4m); AQA_7182_2022_JUNE_02 Q9 (4m); AQA_7182_2022_JUNE_03 Q16 (4m); AQA_7182_2023_JUNE_01 Q4 (2m); AQA_7182_2023_JUNE_01 Q5 (2m); AQA_7182_2023_JUNE_02 Q12 (3m); AQA_7182_2024_JUNE_03 Q18 (3m); AQA_7182_SAMPLE2_02 Q8 (4m); AQA_7182_SAMPLE2_02 Q21 (9m); AQA_7182_SAMPLE_02 Q14 (3m)
- **`4.2.3.2_b1`:** AQA_7181_2022_JUNE_01 Q7.4 (2m); AQA_7181_2022_JUNE_02 Q10.5 (2m); AQA_7182_2021_NOVEMBER_02 Q13 (2m); AQA_7182_2022_JUNE_02 Q16 (2m); AQA_7182_2023_JUNE_02 Q14 (4m); AQA_7182_2024_JUNE_02 Q15 (2m); AQA_7182_2024_JUNE_02 Q16 (1m)
- **`4.2.3.2_b2`:** AQA_7181_2022_JUNE_01 Q7.3 (2m); AQA_7181_2022_JUNE_02 Q10.5 (2m); AQA_7182_2020_NOVEMBER_02 Q16 (2m); AQA_7182_2021_NOVEMBER_01 Q3 (2m); AQA_7182_2024_JUNE_02 Q11 (2m); AQA_7182_2024_JUNE_03 Q24 (1m); AQA_7182_SAMPLE2_01 Q15 (3m)
- **`4.2.3.2_b3`:** AQA_7181_2020_NOVEMBER_01 Q5.1 (2m); AQA_7181_2020_NOVEMBER_01 Q5.2 (2m); AQA_7181_2020_NOVEMBER_02 Q15 (4m); AQA_7181_2020_NOVEMBER_02 Q17 (4m); AQA_7181_2022_JUNE_01 Q6.2 (2m); AQA_7181_2022_JUNE_02 Q11.1 (2m); AQA_7181_2022_JUNE_02 Q11.2 (2m); AQA_7181_2023_JUNE_01 Q3.1 (2m); AQA_7181_2024_JUNE_01 Q9 (2m); AQA_7181_2024_JUNE_02 Q8.1 (2m); AQA_7181_2024_JUNE_02 Q8.2 (2m); AQA_7181_2024_JUNE_02 Q18.1 (2m); AQA_7181_2024_JUNE_02 Q18.2 (2m); AQA_7181_SAMPLE_02 Q5.2 (2m); AQA_7181_SAMPLE_02 Q5.3 (1m); AQA_7181_SAMPLE_02 Q12.5 (1m); AQA_7181_SAMPLE_02 Q12.6 (1m); AQA_7181_SAMPLE_02 Q12.7 (1m); AQA_7181_SAMPLE_02 Q12.9 (2m); AQA_7182_2020_NOVEMBER_01 Q7 (3m); AQA_7182_2020_NOVEMBER_02 Q20 (4m x-over); AQA_7182_2020_NOVEMBER_02 Q21 (4m); AQA_7182_2023_JUNE_02 Q15 (4m); AQA_7182_2023_JUNE_02 Q16 (4m); AQA_7182_2024_JUNE_02 Q22 (2m); AQA_7182_2024_JUNE_03 Q19 (2m); AQA_7182_2025_JUNE_02 Q13 (4m); AQA_7182_SAMPLE2_02 Q17 (4m); AQA_7182_SAMPLE2_02 Q18 (4m); AQA_7182_SAMPLE2_02 Q19 (2m); AQA_7182_SAMPLE2_03 Q35 (4m); AQA_7182_SAMPLE_01 Q4.1 (2m); AQA_7182_SAMPLE_01 Q4.2 (4m); AQA_7182_SAMPLE_02 Q18 (6m); AQA_7182_SAMPLE_02 Q19 (3m)
- **`4.2.3.2_b4`:** AQA_7181_2025_JUNE_01 Q16 (1m); AQA_7181_SAMPLE_01 Q6.1 (6m); AQA_7182_2020_NOVEMBER_02 Q14 (3m); AQA_7182_2025_JUNE_02 Q14 (2m); AQA_7182_SAMPLE2_02 Q11 (2m)
- **`4.2.3.2_b5`:** AQA_7181_2022_JUNE_01 Q6.1 (4m); AQA_7181_2025_JUNE_01 Q15.1 (2m); AQA_7181_2025_JUNE_01 Q15.2 (2m); AQA_7182_2020_NOVEMBER_02 Q20 (4m); AQA_7182_2024_JUNE_02 Q21 (4m); AQA_7182_2025_JUNE_03 Q2 (2m); AQA_7182_2025_JUNE_03 Q3 (2m); AQA_7182_SAMPLE_03 Q18.1 (3m); AQA_7182_SAMPLE_03 Q18.2 (1m)
- **`4.2.3.2_b6`:** AQA_7182_2020_NOVEMBER_02 Q13 (1m); AQA_7182_2022_JUNE_01 Q16 (1m); AQA_7182_2025_JUNE_01 Q14 (2m); AQA_7182_SAMPLE2_02 Q12 (3m); AQA_7182_SAMPLE_01 Q15.1 (2m); AQA_7182_SAMPLE_03 Q6.2 (4m)
- **`4.2.3.2_b7`:** AQA_7182_2022_JUNE_03 Q17 (4m); AQA_7182_SAMPLE2_03 Q3.2 (1m); AQA_7182_SAMPLE2_03 Q3.3 (2m)
- **`4.2.3.2_b8`:** AQA_7182_2023_JUNE_01 Q14 (2m); AQA_7182_2024_JUNE_02 Q12 (4m)
- **`4.2.3.3_b1`:** AQA_7181_2023_JUNE_02 Q10 (4m); AQA_7181_2023_JUNE_02 Q11 (3m); AQA_7182_2024_JUNE_01 Q5 (3m); AQA_7182_SAMPLE2_01 Q13 (2m)
- **`4.2.3.3_b2`:** AQA_7182_2021_NOVEMBER_02 Q21 (4m); AQA_7182_2021_NOVEMBER_02 Q22 (2m); AQA_7182_2021_NOVEMBER_02 Q23 (2m); AQA_7182_2021_NOVEMBER_02 Q24 (2m); AQA_7182_2021_NOVEMBER_03 Q4 (4m); AQA_7182_2022_JUNE_01 Q17 (4m); AQA_7182_2023_JUNE_02 Q17 (2m); AQA_7182_2023_JUNE_02 Q18 (2m); AQA_7182_2023_JUNE_02 Q19 (1m); AQA_7182_2024_JUNE_01 Q5 (3m); AQA_7182_2024_JUNE_02 Q24 (2m); AQA_7182_2024_JUNE_02 Q25 (3m); AQA_7182_2025_JUNE_02 Q16 (3m); AQA_7182_SAMPLE2_01 Q14 (2m); AQA_7182_SAMPLE2_02 Q15 (4m); AQA_7182_SAMPLE2_02 Q16 (4m); AQA_7182_SAMPLE_02 Q21 (2m)
- **`4.2.3.3_b3`:** AQA_7182_2020_NOVEMBER_02 Q22 (7m); AQA_7182_2020_NOVEMBER_03 Q16 (5m); AQA_7182_2021_NOVEMBER_01 Q13 (7m); AQA_7182_2021_NOVEMBER_02 Q20 (4m); AQA_7182_2021_NOVEMBER_03 Q4 (4m); AQA_7182_2022_JUNE_01 Q15 (2m); AQA_7182_2022_JUNE_02 Q15 (7m); AQA_7182_2022_JUNE_03 Q2 (4m); AQA_7182_2023_JUNE_02 Q22 (5m); AQA_7182_2023_JUNE_03 Q31 (4m); AQA_7182_2024_JUNE_01 Q6 (5m); AQA_7182_2024_JUNE_02 Q23 (6m); AQA_7182_2025_JUNE_01 Q9 (6m); AQA_7182_2025_JUNE_02 Q15 (7m); AQA_7182_SAMPLE2_01 Q12 (4m); AQA_7182_SAMPLE2_02 Q14 (3m); AQA_7182_SAMPLE_02 Q20 (4m)
- **`4.2.3_b1`:** AQA_7182_2021_NOVEMBER_02 Q9 (1m); AQA_7182_2024_JUNE_02 Q18 (3m); AQA_7182_SAMPLE2_02 Q21 (9m)
- **`4.2.3_b2`:** AQA_7181_2020_NOVEMBER_02 Q13 (2m); AQA_7181_2024_JUNE_02 Q19 (6m); AQA_7182_2020_NOVEMBER_01 Q12 (3m); AQA_7182_2020_NOVEMBER_02 Q25 (12m x-over); AQA_7182_2022_JUNE_02 Q9 (4m); AQA_7182_2022_JUNE_02 Q10 (1m); AQA_7182_SAMPLE_01 Q10 (4m); AQA_7182_SAMPLE_02 Q24 (12m)
- **`4.2.3_b3`:** AQA_7181_2024_JUNE_02 Q11 (2m); AQA_7182_2020_NOVEMBER_02 Q8 (2m); AQA_7182_2022_JUNE_02 Q19 (12m); AQA_7182_2023_JUNE_02 Q13 (4m); AQA_7182_2024_JUNE_02 Q14 (3m); AQA_7182_2025_JUNE_02 Q20 (12m); AQA_7182_SAMPLE_03 Q19 (2m)
- **`4.2.3_b4`:** AQA_7181_2020_NOVEMBER_02 Q8 (2m); AQA_7181_2022_JUNE_02 Q10.3 (2m); AQA_7181_2022_JUNE_02 Q10.4 (3m); AQA_7182_2020_NOVEMBER_02 Q15 (2m); AQA_7182_2021_NOVEMBER_02 Q18 (2m); AQA_7182_2023_JUNE_02 Q21 (4m); AQA_7182_2025_JUNE_03 Q4 (4m); AQA_7182_SAMPLE_01 Q15.1 (2m)
- **`4.2.3_b5`:** AQA_7182_2023_JUNE_01 Q13 (1m); AQA_7182_2023_JUNE_01 Q14 (2m x-over); AQA_7182_2023_JUNE_01 Q15 (4m x-over); AQA_7182_2024_JUNE_02 Q12 (4m); AQA_7182_2024_JUNE_02 Q13 (4m x-over); AQA_7182_2025_JUNE_02 Q20 (12m)
- **`4.2.3_b6`:** AQA_7182_2024_JUNE_02 Q9 (2m)
- **Applied vignette note:** Q18 uses a fresh covert audio-recording scenario (exact vignette body = 54 words).

Mark schemes are in `p2c-schemes.md`. Generic own-words level grids are in `grids.md`.

---

# Paper 2: Psychology in context (Section C: Research methods)

## Section C: Research methods

## Q01 [12 marks]
*Spec: AQA_PSYCH_4.2.3_b1 (crossover AQA_PSYCH_4.2.3.1_b5, AQA_PSYCH_4.2.3.1_b8, AQA_PSYCH_4.2.3.1_b9, AQA_PSYCH_4.2.3.1_b11)*

Design an experiment to investigate whether listening to instrumental background music affects sixth-form students' recall of a short prose passage.

In your answer you will gain credit for providing appropriate details of the following:

- the experimental design that you would use, with justification
- how you would operationalise and measure the dependent variable
- one extraneous variable that you would control and how you would control it, with justification
- how you would ensure the ethical treatment of participants. **[12 marks]**

## Q02 [4 marks]
*Spec: AQA_PSYCH_4.2.3_b1*

Distinguish between a field experiment and a natural experiment, and explain **one** limitation of a natural experiment. **[4 marks]**

## Q03 [6 marks]
*Spec: AQA_PSYCH_4.2.3_b2*

A psychologist wants to study how shoppers react when someone drops a bag of groceries in a busy supermarket. Explain **one** strength and **one** limitation of using a covert naturalistic observation rather than an overt controlled observation for this study. **[6 marks]**

## Q04 [4 marks]
*Spec: AQA_PSYCH_4.2.3_b3*

Explain **one** strength and **one** limitation of using unstructured interviews rather than structured interviews to investigate sixth-form students' experiences of exam stress. **[4 marks]**

## Q05 [4 marks]
*Spec: AQA_PSYCH_4.2.3_b4*

Explain **two** differences between a correlation and an experiment in psychological research. **[4 marks]**

## Q06 [4 marks]
*Spec: AQA_PSYCH_4.2.3_b5*

Outline what is meant by thematic analysis in content analysis and explain **one** strength of content analysis as a research technique. **[4 marks]**

## Q07 [8 marks]
*Spec: AQA_PSYCH_4.2.3_b6*

Outline and evaluate the use of case studies in psychological research. **[8 marks]**

## Q08 [4 marks]
*Spec: AQA_PSYCH_4.2.3.1_b1 (crossover AQA_PSYCH_4.2.3.1_b2)*

Distinguish between a research aim and a hypothesis, and write an appropriate aim for a study investigating whether daily morning daylight exposure affects office workers' mood. **[4 marks]**

## Q09 [4 marks]
*Spec: AQA_PSYCH_4.2.3.1_b2 (crossover AQA_PSYCH_4.2.3.1_b8)*

A psychologist investigates whether concrete nouns (such as *table* and *apple*) are recalled better than abstract nouns (such as *justice* and *freedom*) on a 20-word free recall test (10 concrete nouns and 10 abstract nouns).

Write an appropriate **directional (one-tailed)** experimental hypothesis and an appropriate **null** hypothesis for this study. **[4 marks]**

## Q10 [6 marks]
*Spec: AQA_PSYCH_4.2.3.1_b3*

A sixth-form college has 400 students: 240 in Year 12 and 160 in Year 13. A researcher wants to select a **stratified sample** of 20 students to complete a survey on revision habits.

Explain how the researcher would obtain this stratified sample (showing your calculations) and explain **one** limitation of stratified sampling. **[6 marks]**

## Q11 [4 marks]
*Spec: AQA_PSYCH_4.2.3.1_b4*

Explain **two** reasons why a psychologist should conduct a pilot study before distributing a large-scale questionnaire on adolescent sleep habits. **[4 marks]**

## Q12 [4 marks]
*Spec: AQA_PSYCH_4.2.3.1_b5 (crossover AQA_PSYCH_4.2.3.1_b9)*

Explain how **AB/BA counterbalancing** controls order effects in a repeated measures design, and outline **one** limitation of a repeated measures design that counterbalancing cannot resolve. **[4 marks]**

## Q13 [12 marks]
*Spec: AQA_PSYCH_4.2.3.1_b6 (crossover AQA_PSYCH_4.2.3_b2, AQA_PSYCH_4.2.3.1_b8, AQA_PSYCH_4.2.3.1_b11, AQA_PSYCH_4.2.3.1_b14)*

Design a naturalistic observation to investigate helping behaviour among adult commuters during the morning rush hour at a railway station.

In your answer you will gain credit for providing appropriate details of the following:

- at least two operationalised behavioural categories you would use to record helping behaviour
- the sampling method (event sampling or time sampling) you would use, with justification
- how you would assess inter-observer reliability
- how you would address ethical considerations in this observation. **[12 marks]**

## Q14 [4 marks]
*Spec: AQA_PSYCH_4.2.3.1_b7*

Explain **one** advantage of using open questions and **one** advantage of using closed questions in a questionnaire about workplace stress. **[4 marks]**

## Q15 [4 marks]
*Spec: AQA_PSYCH_4.2.3.1_b8*

Distinguish between an extraneous variable and a confounding variable, using an example from a memory experiment to illustrate your answer. **[4 marks]**

## Q16 [4 marks]
*Spec: AQA_PSYCH_4.2.3.1_b9 (crossover AQA_PSYCH_4.2.3.1_b5)*

Explain how **random allocation** and **standardisation** each help to control extraneous variables in an independent groups experiment. **[4 marks]**

## Q17 [4 marks]
*Spec: AQA_PSYCH_4.2.3.1_b10 (crossover AQA_PSYCH_4.2.3.1_b9)*

Distinguish between a **single-blind** procedure and a **double-blind** procedure, explaining how a double-blind procedure reduces both demand characteristics and investigator effects in a study testing a new memory-training programme. **[4 marks]**

## Q18 [6 marks]
*Spec: AQA_PSYCH_4.2.3.1_b11*

A university researcher plans to place hidden microphones on tables in a sixth-form common room to record students' private lunchtime conversations about body image without telling them. Afterwards, the researcher intends to publish full transcripts including each student's first name and tutor group in an online journal so other schools can read the findings.

Identify **two** ethical issues raised by this study under the British Psychological Society's *Code of Human Research Ethics* (2021) and explain how the researcher could deal with each issue. **[6 marks]**

## Q19 [8 marks]
*Spec: AQA_PSYCH_4.2.3.1_b12*

Outline and evaluate the role of peer review in the scientific process. **[8 marks]**

## Q20 [4 marks]
*Spec: AQA_PSYCH_4.2.3.1_b13*

Explain **two** ways in which psychological research into treatments for mental health disorders can have positive implications for the economy. **[4 marks]**

## Q21 [4 marks]
*Spec: AQA_PSYCH_4.2.3.1_b14*

Explain how a psychologist would assess the **test–retest reliability** of a newly created anxiety questionnaire, and explain **one** way the questionnaire could be improved if reliability is found to be low. **[4 marks]**

## Q22 [6 marks]
*Spec: AQA_PSYCH_4.2.3.1_b15*

Distinguish between **concurrent validity** and **ecological validity**, and explain how a researcher could assess the concurrent validity of a newly designed workplace stress scale. **[6 marks]**

## Q23 [8 marks]
*Spec: AQA_PSYCH_4.2.3.1_b16*

Outline and evaluate **falsifiability** and **replicability** as features of science in psychology. **[8 marks]**

## Q24 [4 marks]
*Spec: AQA_PSYCH_4.2.3.1_b17*

Outline the purpose of the **Abstract** and the **Discussion** section in a psychological research report. **[4 marks]**

## Q25 [4 marks]
*Spec: AQA_PSYCH_4.2.3.2_b1*

Explain **one** strength and **one** limitation of collecting qualitative data rather than quantitative data in an interview study on bereavement. **[4 marks]**

## Q26 [4 marks]
*Spec: AQA_PSYCH_4.2.3.2_b2*

Explain **one** strength and **one** limitation of using a meta-analysis in psychological research. **[4 marks]**

## Q27 [4 marks]
*Spec: AQA_PSYCH_4.2.3.2_b2*

Distinguish between primary data and secondary data, and explain **one** limitation of using secondary data. **[4 marks]**

## Q28 [4 marks]
*Spec: AQA_PSYCH_4.2.3.2_b3*

Nine participants completed a 40-word memory recall test. Their scores are shown in **Table 1**.

**Table 1: Number of words recalled by each participant**

| Participant | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Words recalled | 12 | 14 | 14 | 15 | 16 | 17 | 18 | 19 | 37 |

Calculate the **mean** and **median** for the data in **Table 1** (show your workings) and explain why the median is the more appropriate measure of central tendency for this dataset. **[4 marks]**

## Q29 [4 marks]
*Spec: AQA_PSYCH_4.2.3.2_b4*

A researcher asked 40 sixth-form students whether they preferred taking digital notes or handwritten notes in lessons. Twenty-four students preferred digital notes and 16 preferred handwritten notes.

Calculate the percentage of students who preferred digital notes and express the ratio of digital-note to handwritten-note preferences in its simplest whole-number form. Then explain why a **bar chart**, rather than a histogram, should be used to display these data. **[4 marks]**

## Q30 [4 marks]
*Spec: AQA_PSYCH_4.2.3.2_b5*

After a sixth-form psychology quiz marked out of 100, the teacher calculated the following measures of central tendency:

- **Mean:** 74.2
- **Median:** 81.0
- **Mode:** 86.0

Identify the type of skewed distribution shown by these figures and explain what this distribution indicates about students' performance on the quiz. **[4 marks]**

## Q31 [4 marks]
*Spec: AQA_PSYCH_4.2.3.2_b6 (crossover AQA_PSYCH_4.2.3_b4)*

A psychologist investigates the relationship between weekly evening screen hours and self-reported sleep quality among 20 sixth-formers and calculates a correlation coefficient of *r* = −0.78 (*p* < 0.01).

Interpret what this correlation coefficient shows about the relationship between the two co-variables, and explain why the psychologist cannot conclude that evening screen use causes poor sleep. **[4 marks]**

## Q32 [4 marks]
*Spec: AQA_PSYCH_4.2.3.2_b7*

Distinguish between **ordinal** and **interval** levels of measurement, giving an example of each from psychological research. **[4 marks]**

## Q33 [4 marks]
*Spec: AQA_PSYCH_4.2.3.2_b8 (crossover AQA_PSYCH_4.2.3_b5)*

Outline how a researcher would carry out **coding** in a content analysis of national newspaper articles about depression. **[4 marks]**

## Q34 [4 marks]
*Spec: AQA_PSYCH_4.2.3.3_b1 (crossover AQA_PSYCH_4.2.3.3_b2)*

A psychologist investigated whether a five-minute guided breathing exercise affected sixth-form students' anxiety before giving a class presentation. Ten students rated their presentation anxiety on a scale from 1 (no anxiety) to 20 (extreme anxiety) before the breathing exercise and again immediately after the breathing exercise.

The results are shown in **Table 1**.

**Table 1: Presentation anxiety ratings before and after the guided breathing exercise**

| Participant | Anxiety rating before breathing exercise | Anxiety rating after breathing exercise |
| --- | :---: | :---: |
| 1 | 16 | 12 |
| 2 | 14 | 11 |
| 3 | 11 | 11 |
| 4 | 18 | 13 |
| 5 | 12 | 14 |
| 6 | 15 | 10 |
| 7 | 9 | 7 |
| 8 | 17 | 14 |
| 9 | 13 | 9 |
| 10 | 15 | 12 |

The psychologist used the sign test to analyse the data and tested a non-directional (two-tailed) hypothesis at the 5% level of significance (*p* ≤ 0.05).

**Table 2: Critical values of *S* for the sign test**

| *N* | One-tailed test (*p* ≤ 0.05) | Two-tailed test (*p* ≤ 0.05) |
| :---: | :---: | :---: |
| 7 | 0 | 0 |
| 8 | 1 | 0 |
| 9 | 1 | 1 |
| 10 | 1 | 1 |

*Calculated S must be equal to or less than the critical value for the result to be significant.*

Calculate the value of *S* for the data in **Table 1** (show your workings) and state whether the result is significant at the 5% level for a two-tailed test, explaining your decision with reference to **Table 2**. **[4 marks]**

## Q35 [6 marks]
*Spec: AQA_PSYCH_4.2.3.3_b2 (crossover AQA_PSYCH_4.2.3.3_b1)*

A sleep researcher predicted that stopping caffeine consumption after 2 pm would **increase** university students' average nightly sleep duration. Twelve students recorded their mean nightly sleep (in hours) for one week before the caffeine curfew and for one week during the curfew. The results are shown in **Table 1**.

**Table 1: Mean nightly sleep duration (hours) before and during the caffeine curfew**

| Participant | Before curfew | During curfew |
| --- | :---: | :---: |
| 1 | 6.5 | 7.5 |
| 2 | 7.0 | 7.5 |
| 3 | 6.0 | 6.0 |
| 4 | 5.5 | 6.5 |
| 5 | 7.5 | 7.0 |
| 6 | 6.0 | 7.0 |
| 7 | 6.5 | 7.0 |
| 8 | 5.0 | 6.0 |
| 9 | 7.0 | 7.0 |
| 10 | 6.0 | 6.5 |
| 11 | 5.5 | 6.5 |
| 12 | 6.5 | 7.5 |

**Table 2: Critical values of *S* for the sign test (one-tailed)**

| *N* | *p* ≤ 0.05 (one-tailed) | *p* ≤ 0.01 (one-tailed) |
| :---: | :---: | :---: |
| 9 | 1 | 0 |
| 10 | 1 | 0 |
| 11 | 2 | 1 |
| 12 | 2 | 1 |

*Calculated S must be equal to or less than the critical value for the result to be significant.*

Calculate *S* for the data in **Table 1** (show your workings), state whether the result is significant at *p* ≤ 0.05 and at *p* ≤ 0.01 for a one-tailed test (with reference to **Table 2**), and explain why psychologists must weigh the risk of **Type I** and **Type II** errors when choosing between the 5% and 1% significance levels. **[6 marks]**

## Q36 [6 marks]
*Spec: AQA_PSYCH_4.2.3.3_b3 (crossover AQA_PSYCH_4.2.3.2_b7, AQA_PSYCH_4.2.3.1_b5)*

A researcher tests whether a 20-minute outdoor walk improves mood compared with sitting quietly indoors. Forty adult volunteers are randomly allocated into two separate groups of 20: Group A completes the outdoor walk, and Group B sits quietly indoors. Afterwards, every participant rates their current mood on a subjective scale from 1 (very low mood) to 10 (very positive mood).

Explain why the **Mann-Whitney U test** is the most appropriate inferential statistical test to analyse these data, justifying this choice with reference to **three** criteria. **[6 marks]**
