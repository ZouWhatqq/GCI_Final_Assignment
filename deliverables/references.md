# List of References — Zou_What

GCI World 2026 Final Assignment · Company A Contract-Renewal Retention Program

All external sources were opened and checked on 28 Nov 2026. Each entry says which slide uses it and how it informs the proposal.

## External sources

1. **CTIA 2025 Annual Survey**, via RCR Wireless, "Cellular by the numbers: CTIA's 2025 survey reveals growth in demand" (19 Sep 2025).
   https://www.rcrwireless.com/20250919/5g/cellular-demand-in-2025-ctia
   *Used on slide 3:* 579 million US wireless connections, 1.7 per person. Shows the market is saturated, so growth must come from keeping customers.

2. **AT&T**, "AT&T Reports Strong Fourth-Quarter and Full-Year 2025 Financial Performance" (28 Jan 2026).
   https://about.att.com/story/2026/4q-earnings-2025.html
   *Used on slide 3:* postpaid phone churn 0.98% a month. Benchmark for real-world churn.

3. **T-Mobile**, "T-Mobile Delivers Best-in-Class Customer Results in Q4…" (11 Feb 2026).
   https://www.t-mobile.com/news/business/t-mobile-q4-2025-earnings
   *Used on slide 3:* postpaid phone churn 1.02% and prepaid churn 2.76% a month (Q4 2025). Our base case of 1.5% a month sits between these two rates.

4. **Verizon**, "Verizon reports 3Q 2025 earnings, reiterates full-year financial guidance" (29 Oct 2025).
   https://www.verizon.com/about/news/verizon-reports-3q-2025-earnings-reiterates-full-year-financial-guidance
   *Used on slides 3, 13, 14:* postpaid phone churn 0.91%; Consumer segment EBITDA margin 43.0% (the margin used to value a saved customer); Consumer postpaid churn 1.12% (low-churn sensitivity case).

5. **Simon-Kucher**, "Telco customer inflow: accelerating volume comes at a cost of value" — Global Telecom Study 2026, 18,000 consumers in 35 markets (2 Jun 2026).
   https://www.simon-kucher.com/en/insights/telco-customer-inflow-accelerating-volume-comes-cost-value
   *Used on slide 3:* about 30% of customers globally are actively considering switching operator (28% in 2024). Shows churn pressure is rising.

6. **Simon-Kucher**, "2025 Global Telecommunications Study", 15,700+ consumers in 31 markets (2025).
   https://www.simon-kucher.com/en/insights/2025-global-telecommunications-study
   *Used on slide 3:* 95% of customer lifetime value comes from customers with 3+ years of tenure. Supports spending on retention at the contract-end point.

## Data and tools

7. **Company A dataset** (`Client.csv`, `Record.csv`, 100,000 customers) and *Company A Dataset Overview*, GCI World 2026 Final Assignment materials. All Company A numbers on slides 4–14 are reproduced in `Zou_What.ipynb`.
8. **Software:** Python 3.11, pandas, NumPy, scikit-learn (Logistic Regression), LightGBM (chosen model; SHAP values via `pred_contrib`), AutoGluon (AutoML comparison), matplotlib.
9. **GCI Final Assignment — Practical Guide & Examples** and *Sample Slides from Past Outstanding Students* (course materials): used for the 7-part slide structure.

## Generative AI

10. **Claude (Anthropic)** — used for code assistance, discussion of analysis steps, checking sources and drafting slide text. All numbers were produced by the code in the notebook and reviewed by the author.
    Chat link: **[paste exported chat URL here]**
