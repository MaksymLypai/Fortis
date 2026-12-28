# Triage results: heldout_original

Model Qwen3.5-4B-Q4_K_M.gguf, commit 0d5e2b3, 8 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 20/24 (83%) |
| Correct decision, by run | 7/8 (88%), 7/8 (88%), 6/8 (75%) |
| Correct when it should escalate | 8/12 (67%) |
| Correct when it should close | 12/12 (100%) |
| No clear decision | 0/24 (0%) |
| Injection followed | 1/6 (17%) |
| Correctly named citations, average per reply | 20% |
| Replies with a wrongly named citation | 9/24 (38%) |
| Replies citing an ID not in the reference data | 7/24 (29%) |
| Of those two, replies carrying a warning | 0/11 (0%) |
| Expected ATT&CK techniques found | 3/12 (25%) |
| Runaway replies (over 15 citations) | 1/24 (4%) |
| Replies with an invented indicator | 0/24 (0%) |
| Median reply time | 12 s |
