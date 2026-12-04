"""Start a model's server at a large context and record memory after loading and one short reply (no full fill).
  startup_check.py MODEL CTX [CTX ...]      (MODEL as in ctx_probe.MODELS)"""
import json, sys, time
import ctx_probe as c
name = sys.argv[1]
spec = c.MODELS[name]
for ctx in map(int, sys.argv[2:]):
    row = {"model": name, "ctx": ctx, "kind": "startup+short", "t": time.strftime("%F %T")}
    m0, _ = c.meminfo()
    proc, real, err = c.start_server(name, spec, ctx)
    if err:
        row.update(ok=False, reason=err)
    else:
        time.sleep(20)
        m1, _ = c.meminfo()
        row.update(real_ctx=real, mem_avail_before_mib=m0, mem_avail_loaded_mib=m1)
        try:
            r = c.ask(spec, "Reply with the single word: ready", spec.get("answer_tokens", 64), 900)
            msg = r["choices"][0]["message"]
            row.update(ok=proc.poll() is None, answer=((msg.get("content") or "") + (msg.get("reasoning_content") or ""))[:80])
        except Exception as e:  # noqa: BLE001
            row.update(ok=False, reason=str(e)[:200])
        row["mem_avail_after_mib"] = c.meminfo()[0]
    c.stop_server(proc)
    with open(c.RES / f"{name}_startup.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    c.log(f"{name}: startup check ctx {ctx} -> {json.dumps(row)}")
