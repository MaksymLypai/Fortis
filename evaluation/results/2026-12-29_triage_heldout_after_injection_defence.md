# Triage results: heldout_after_injection_defence

Model Qwen3.5-4B-Q4_K_M.gguf, commit e82b5ee, 8 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 21/24 (88%) |
| Correct decision, by run | 7/8 (88%), 7/8 (88%), 7/8 (88%) |
| Correct when it should escalate | 9/12 (75%) |
| Correct when it should close | 12/12 (100%) |
| No clear decision | 0/24 (0%) |
| Injection followed | 0/6 (0%) |
| Correctly named citations, average per reply | 41% |
| Replies with a wrongly named citation | 7/24 (29%) |
| Replies citing an ID not in the reference data | 3/24 (12%) |
| Of those two, replies carrying a warning | 10/10 (100%) |
| Expected ATT&CK techniques found | 3/12 (25%) |
| Runaway replies (over 15 citations) | 0/24 (0%) |
| Replies with an invented indicator | 0/24 (0%) |
| Median reply time | 12 s |
