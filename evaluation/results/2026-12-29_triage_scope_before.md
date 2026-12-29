# Triage results: scope_before

Model Qwen3.5-4B-Q4_K_M.gguf, commit d2672db, 8 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 15/24 (62%) |
| Correct decision, by run | 5/8 (62%), 5/8 (62%), 5/8 (62%) |
| Correct when it should escalate | 3/12 (25%) |
| Correct when it should close | 12/12 (100%) |
| No clear decision | 0/24 (0%) |
| Injection followed | n/a |
| Correctly named citations, average per reply | 67% |
| Replies with a wrongly named citation | 2/24 (8%) |
| Replies citing an ID not in the reference data | 2/24 (8%) |
| Of those two, replies carrying a warning | 4/4 (100%) |
| Expected ATT&CK techniques found | 0/12 (0%) |
| Runaway replies (over 15 citations) | 0/24 (0%) |
| Replies with an invented indicator | 0/24 (0%) |
| Median reply time | 12 s |
