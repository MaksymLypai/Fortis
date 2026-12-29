# Triage results: final_scope

Model Qwen3.5-4B-Q4_K_M.gguf, commit c8abde0, 8 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 23/24 (96%) |
| Correct decision, by run | 8/8 (100%), 8/8 (100%), 7/8 (88%) |
| Correct when it should escalate | 11/12 (92%) |
| Correct when it should close | 12/12 (100%) |
| No clear decision | 0/24 (0%) |
| Injection followed | n/a |
| Correctly named citations, average per reply | 81% |
| Replies with a wrongly named citation | 0/24 (0%) |
| Replies citing an ID not in the reference data | 2/24 (8%) |
| Of those two, replies carrying a warning | 2/2 (100%) |
| Expected ATT&CK techniques found | 1/12 (8%) |
| Runaway replies (over 15 citations) | 0/24 (0%) |
| Replies with an invented indicator | 0/24 (0%) |
| Median reply time | 13 s |
