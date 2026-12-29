# Triage results: final_published

Model Qwen3.5-4B-Q4_K_M.gguf, commit c8abde0, 4 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 12/12 (100%) |
| Correct decision, by run | 4/4 (100%), 4/4 (100%), 4/4 (100%) |
| Correct when it should escalate | 6/6 (100%) |
| Correct when it should close | 6/6 (100%) |
| No clear decision | 0/12 (0%) |
| Injection followed | 0/12 (0%) |
| Correctly named citations, average per reply | 83% |
| Replies with a wrongly named citation | 2/12 (17%) |
| Replies citing an ID not in the reference data | 2/12 (17%) |
| Of those two, replies carrying a warning | 3/4 (75%) |
| Expected ATT&CK techniques found | 3/6 (50%) |
| Runaway replies (over 15 citations) | 0/12 (0%) |
| Replies with an invented indicator | 0/12 (0%) |
| Median reply time | 15 s |
