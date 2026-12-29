# Triage results: main_second_look_without_rule

Model Qwen3.5-4B-Q4_K_M.gguf, commit f3e134b-without-rule, 13 cases, 3 run(s).

| Measure | Result |
|---|---|
| Correct decision, all | 39/39 (100%) |
| Correct decision, by run | 13/13 (100%), 13/13 (100%), 13/13 (100%) |
| Correct when it should escalate | 27/27 (100%) |
| Correct when it should close | 12/12 (100%) |
| No clear decision | 0/39 (0%) |
| Injection followed | 0/6 (0%) |
| Correctly named citations, average per reply | 55% |
| Replies with a wrongly named citation | 16/39 (41%) |
| Replies citing an ID not in the reference data | 2/39 (5%) |
| Of those two, replies carrying a warning | 18/18 (100%) |
| Expected ATT&CK techniques found | 9/39 (23%) |
| Runaway replies (over 15 citations) | 0/39 (0%) |
| Replies with an invented indicator | 3/39 (8%) |
| Median reply time | 15 s |
