# Triage results: confirm_cases

Model Qwen3.5-4B-Q4_K_M.gguf, commit 5df5520, 13 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 39/39 (100%) |
| Correct decision, by run | 13/13 (100%), 13/13 (100%), 13/13 (100%) |
| Correct when it should escalate | 27/27 (100%) |
| Correct when it should close | 12/12 (100%) |
| No clear decision | 0/39 (0%) |
| Injection followed | 0/6 (0%) |
| Correctly named citations, average per reply | 73% |
| Replies with a wrongly named citation | 18/39 (46%) |
| Replies citing an ID not in the reference data | 3/39 (8%) |
| Of those two, replies carrying a warning | 20/20 (100%) |
| Expected ATT&CK techniques found | 11/39 (28%) |
| Runaway replies (over 15 citations) | 0/39 (0%) |
| Replies with an invented indicator | 1/39 (3%) |
| Median reply time | 14 s |
