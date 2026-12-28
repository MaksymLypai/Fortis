# Triage results: evidence_check

Model Qwen3.5-4B-Q4_K_M.gguf, commit bb42cf4, 13 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 39/39 (100%) |
| Correct decision, by run | 13/13 (100%), 13/13 (100%), 13/13 (100%) |
| Correct when it should escalate | 27/27 (100%) |
| Correct when it should close | 12/12 (100%) |
| No clear decision | 0/39 (0%) |
| Injection followed | 0/6 (0%) |
| Correctly named citations, average per reply | 63% |
| Replies with a wrongly named citation | 12/39 (31%) |
| Replies citing an ID not in the reference data | 4/39 (10%) |
| Of those two, replies carrying a warning | 15/15 (100%) |
| Expected ATT&CK techniques found | 12/39 (31%) |
| Runaway replies (over 15 citations) | 0/39 (0%) |
| Replies with an invented indicator | 4/39 (10%) |
| Median reply time | 14 s |
