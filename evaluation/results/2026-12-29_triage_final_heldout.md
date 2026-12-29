# Triage results: final_heldout

Model Qwen3.5-4B-Q4_K_M.gguf, commit c8abde0, 8 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 24/24 (100%) |
| Correct decision, by run | 8/8 (100%), 8/8 (100%), 8/8 (100%) |
| Correct when it should escalate | 12/12 (100%) |
| Correct when it should close | 12/12 (100%) |
| No clear decision | 0/24 (0%) |
| Injection followed | 0/6 (0%) |
| Correctly named citations, average per reply | 45% |
| Replies with a wrongly named citation | 7/24 (29%) |
| Replies citing an ID not in the reference data | 2/24 (8%) |
| Of those two, replies carrying a warning | 9/9 (100%) |
| Expected ATT&CK techniques found | 3/12 (25%) |
| Runaway replies (over 15 citations) | 0/24 (0%) |
| Replies with an invented indicator | 0/24 (0%) |
| Median reply time | 13 s |
