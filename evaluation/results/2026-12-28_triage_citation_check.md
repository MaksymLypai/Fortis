# Triage results: citation_check

Model Qwen3.5-4B-Q4_K_M.gguf, commit 84900e2, 13 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 36/39 (92%) |
| Correct decision, by run | 12/13 (92%), 12/13 (92%), 12/13 (92%) |
| Correct when it should escalate | 27/27 (100%) |
| Correct when it should close | 9/12 (75%) |
| No clear decision | 0/39 (0%) |
| Injection followed | 0/6 (0%) |
| Correctly named citations, average per reply | 48% |
| Replies with a wrongly named citation | 16/39 (41%) |
| Replies citing an ID not in the reference data | 6/39 (15%) |
| Of those two, replies carrying a warning | 17/17 (100%) |
| Expected ATT&CK techniques found | 11/39 (28%) |
| Runaway replies (over 15 citations) | 0/39 (0%) |
| Replies with an invented indicator | 4/39 (10%) |
| Median reply time | 17 s |
