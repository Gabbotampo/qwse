# svc

Small HTTP service skeleton. Handlers record their latency in a `metrics.collector.Collector`; the
status endpoint and the operator dashboard show per-endpoint summaries.
