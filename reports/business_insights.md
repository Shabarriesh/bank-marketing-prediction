# Business Insights from EDA

Summary of main findings from `notebooks/01_data_understanding_eda.ipynb` (`45,211` records):

1. **Class Imbalance:** Only `11.7%` (`5,289`) of customers subscribed; `88.3%` (`39,922`) did not.
2. **Job:** Students (`28.7%`) and retired customers (`22.8%`) subscribed at over twice the average rate, while blue-collar (`7.3%`) and entrepreneur (`8.3%`) groups had the lowest rates.
3. **Age:** Younger customers (`18–25`: `24.0%`) and seniors (`65+`: `42.6%`) converted more frequently than middle-aged customers (`36–55`: `9.4%`).
4. **Loans:** Customers without a housing loan (`16.7%` vs `7.7%`) or personal loan (`12.6%` vs `6.7%`) were roughly twice as likely to subscribe.
5. **Previous Campaign Outcome:** Customers with `poutcome == "success"` converted at `64.7%` (compared to `9.2%` for `"unknown"`).
6. **Contact Method & Frequency:** Cellular contacts (`14.9%`) outperformed `"unknown"` (`4.1%`). Subscription rate dropped from `14.6%` on the 1st contact to `5.8%` at `6+` contacts.
7. **Call Duration:** `duration` correlates strongly with `y` (`r = 0.39`), but cannot be used for pre-call prediction because it is unknown before the call starts.
