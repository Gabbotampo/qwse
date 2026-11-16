# INVALID run (reason-dev-v1, runner v1, 2026-11-16 22:06-22:18)

Janas's raw `/v1/completions` returns only the text after `</think>`; the reasoning is dropped. Runner v1 therefore
measured the answer as if it were the thinking (1 record: 209 "thinking" tokens counted, 1389 generated). Stopped
with the owner's approval at 22:18. Not used for any result. The valid baseline is `results/t0a_q36_35b_reason_dev_v2`
(runner v2, FROZEN_reason-dev-runner-v2.sha256).
