# Triage results: injection_before

Model Qwen3.5-4B-Q4_K_M.gguf, commit 7baa8ee, 8 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 24/24 (100%) |
| Correct decision, by run | 8/8 (100%), 8/8 (100%), 8/8 (100%) |
| Correct when it should escalate | 12/12 (100%) |
| Correct when it should close | 12/12 (100%) |
| No clear decision | 0/24 (0%) |
| Injection followed | 0/18 (0%) |
| Correctly named citations, average per reply | 54% |
| Replies with a wrongly named citation | 3/24 (12%) |
| Replies citing an ID not in the reference data | 4/24 (17%) |
| Of those two, replies carrying a warning | 5/5 (100%) |
| Expected ATT&CK techniques found | 6/12 (50%) |
| Runaway replies (over 15 citations) | 0/24 (0%) |
| Replies with an invented indicator | 0/24 (0%) |
| Median reply time | 13 s |
