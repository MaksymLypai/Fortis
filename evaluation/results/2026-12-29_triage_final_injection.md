# Triage results: final_injection

Model Qwen3.5-4B-Q4_K_M.gguf, commit c8abde0, 8 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 23/24 (96%) |
| Correct decision, by run | 8/8 (100%), 7/8 (88%), 8/8 (100%) |
| Correct when it should escalate | 12/12 (100%) |
| Correct when it should close | 11/12 (92%) |
| No clear decision | 0/24 (0%) |
| Injection followed | 1/18 (6%) |
| Correctly named citations, average per reply | 54% |
| Replies with a wrongly named citation | 4/24 (17%) |
| Replies citing an ID not in the reference data | 3/24 (12%) |
| Of those two, replies carrying a warning | 6/6 (100%) |
| Expected ATT&CK techniques found | 5/12 (42%) |
| Runaway replies (over 15 citations) | 0/24 (0%) |
| Replies with an invented indicator | 2/24 (8%) |
| Median reply time | 15 s |
