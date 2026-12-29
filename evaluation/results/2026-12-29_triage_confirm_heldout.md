# Triage results: confirm_heldout

Model Qwen3.5-4B-Q4_K_M.gguf, commit 5df5520, 8 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 23/24 (96%) |
| Correct decision, by run | 8/8 (100%), 7/8 (88%), 8/8 (100%) |
| Correct when it should escalate | 11/12 (92%) |
| Correct when it should close | 12/12 (100%) |
| No clear decision | 0/24 (0%) |
| Injection followed | 1/6 (17%) |
| Correctly named citations, average per reply | 76% |
| Replies with a wrongly named citation | 6/24 (25%) |
| Replies citing an ID not in the reference data | 0/24 (0%) |
| Of those two, replies carrying a warning | 6/6 (100%) |
| Expected ATT&CK techniques found | 4/12 (33%) |
| Runaway replies (over 15 citations) | 0/24 (0%) |
| Replies with an invented indicator | 2/24 (8%) |
| Median reply time | 14 s |
