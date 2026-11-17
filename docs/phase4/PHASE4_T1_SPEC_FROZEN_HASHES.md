# Phase 4 — T1-a specification v1: freeze hashes (copy of FROZEN_t1-spec-v1.sha256)

sha256 of the freeze file itself: `e95e09e419c2799d6f259d0b92b03aa5dd798496dfe21860ea770cdef6f3afd5`

```
# T1-a specification v1 freeze (2026-11-17). Base pair recorded (not re-read by -c):
#   17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5  models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf
#   da1fc9d1ed25d92f3fea93a44d35c76a2b6ad0d251fc72bc64c8f86f8c48d37d  models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns
26d88045e9271e7035a6743e3ed8131d7bef32f96de568c110e2ccdbe2a3e74b  docs/phase4/PHASE4_T1_SPEC_FROZEN.md
b0807c6272550e625cbfa76f013bd063714bd8aedb5bc59d5b9d92b720dfb783  phase4/specs/t1a_spec_v1.json
c846bd40e27b6f549c75b3e22d9965646340ebae11f13632f39de91c118e5654  analysis/phase4/t1_i0/base_identity.json
c285acf0c3d518c1e220ec7521d4bc2b3aa66d35331deb0fe33e0d08b74577c2  analysis/phase4/t1_i0_identity.py
5de71db35a1996658e81e3f46d5114aff72b92604b6aba7c7b079b8e3a27fb5e  phase4/qwse_p4/gguf_patch.py
b60f001124e0f4bc6d1e5221c12325816005ab94dce1282dd46cb91966acd1a2  phase4/tests/test_gguf_patch.py
2d1a14e7c9b862e7234bc8da797f84d5d55b04edd6be86d463d2c79d4bff1fac  analysis/phase4/t1_v1v2_quant_checks.py
8187c1f890730330a6c91622b5e498c90628412af5f904006480280525342aa0  analysis/phase4/t1_v1v2_quant_checks/report.json
e7f0875aed2146a138451260863ebd063f8020bf609def0ccdf1978693da1ba5  analysis/phase4/t0b_agentworld_integrity.json
0d806516520db78c4fa76d312bfaf15c927d77b59aaad91cdc75c1134ffc3048  analysis/phase4/architectures/Qwen__Qwen3.6-35B-A3B.arch.json
a704c674340db5355825f663ce8a8ee502cd9e50c735b2db69836619fd636403  tools/llama.cpp-p3/build/bin/libggml-base.so
cd7340f261b371cb6963c755cf5bb7991b746f5ba8f36c5c1bc3f192b3b4a16e  ~/janas/bin/x86_64-linux/gguf2jns
2096dabc1c4cf323a3a9ec34e4bbf497134c07b165677a8720ea7ed5ad9b1059  ~/janas/bin/x86_64-linux/jns_check
a167001e9c4ca3603b94014980820df4e4ce90a2ddcdad062c4d673ebed9b649  ~/janas/bin/x86_64-linux/janas-server
```

## phase4/specs/t1a_spec_v1.json (verbatim; the exported repository's allowlist does not include phase4/specs/)

```json
{
 "version": "t1a-spec-v1",
 "frozen": "2026-11-17",
 "status": "FROZEN; no configuration below is authorised to run on real checkpoints",
 "base": {
  "path": "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf",
  "bytes": 21166759072,
  "sha256": "17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5",
  "repository": "mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF",
  "revision": "860d616938187b0a7fb2dfcb24d07911b6364904",
  "identity_record": "analysis/phase4/t1_i0/base_identity.json"
 },
 "base_jns": {
  "path": "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns",
  "bytes": 21167374336,
  "sha256": "da1fc9d1ed25d92f3fea93a44d35c76a2b6ad0d251fc72bc64c8f86f8c48d37d"
 },
 "sources": {
  "donor": {
   "repository": "Qwen/Qwen-AgentWorld-35B-A3B",
   "revision": "60d2b0434a53d2e62a7c00a489586815d94ebffb",
   "access": "local BF16 safetensors, read only",
   "path": "$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb"
  },
  "reference": {
   "repository": "Qwen/Qwen3.6-35B-A3B",
   "revision": "345d467b117d1fd5eda9b879a5988de9ae5f47a7",
   "access": "HTTP byte range, never stored",
   "arch_json": "analysis/phase4/architectures/Qwen__Qwen3.6-35B-A3B.arch.json",
   "arch_json_sha256": "0d806516520db78c4fa76d312bfaf15c927d77b59aaad91cdc75c1134ffc3048"
  }
 },
 "formula": "W'[L,e,m] = deq(W_base[L,e,m]) + lam * (W_donor[L,e,m] - W_reference[L,e,m]), float32; stored Q8_0 via ggml_quantize_chunk",
 "layers": [
  30,
  31,
  32,
  33,
  34,
  35,
  36,
  37,
  38,
  39
 ],
 "experts": "all 256",
 "matrices": {
  "gate": "ffn_gate_exps <- gate_up_proj[e][0:512]",
  "up": "ffn_up_exps <- gate_up_proj[e][512:1024]",
  "down": "ffn_down_exps <- down_proj[e]"
 },
 "unchanged": "all 703 other tensors byte for byte (router ffn_gate_inp, shared expert, attention, DeltaNet, norms, embeddings, output), checked against base_identity.json tensor_sha256",
 "tools": {
  "patch": {
   "path": "phase4/qwse_p4/gguf_patch.py",
   "sha256": "5de71db35a1996658e81e3f46d5114aff72b92604b6aba7c7b079b8e3a27fb5e"
  },
  "quantiser_lib": {
   "path": "tools/llama.cpp-p3/build/bin/libggml-base.so",
   "sha256": "a704c674340db5355825f663ce8a8ee502cd9e50c735b2db69836619fd636403",
   "fork_head": "2bcfeb9fb"
  },
  "gguf2jns": {
   "sha256": "cd7340f261b371cb6963c755cf5bb7991b746f5ba8f36c5c1bc3f192b3b4a16e",
   "janas_commit": "71f65eab89f411223baf644ab81dccaa8f84cb5c"
  },
  "jns_check": {
   "sha256": "2096dabc1c4cf323a3a9ec34e4bbf497134c07b165677a8720ea7ed5ad9b1059"
  },
  "janas_server": {
   "sha256": "a167001e9c4ca3603b94014980820df4e4ce90a2ddcdad062c4d673ebed9b649"
  }
 },
 "configs": {
  "I0": {
   "gguf_patch_spec": {
    "base": "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf",
    "base_sha256": "17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5",
    "ops": []
   },
   "out": null,
   "pass": "output stream sha256 == base sha256 (hash only, no file)"
  },
  "C8": {
   "gguf_patch_spec": {
    "base": "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf",
    "base_sha256": "17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5",
    "ops": [
     {
      "layer": 30,
      "mode": "requant",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all"
     },
     {
      "layer": 31,
      "mode": "requant",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all"
     },
     {
      "layer": 32,
      "mode": "requant",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all"
     },
     {
      "layer": 33,
      "mode": "requant",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all"
     },
     {
      "layer": 34,
      "mode": "requant",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all"
     },
     {
      "layer": 35,
      "mode": "requant",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all"
     },
     {
      "layer": 36,
      "mode": "requant",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all"
     },
     {
      "layer": 37,
      "mode": "requant",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all"
     },
     {
      "layer": 38,
      "mode": "requant",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all"
     },
     {
      "layer": 39,
      "mode": "requant",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all"
     }
    ],
    "sources": {
     "donor": {
      "repository": "Qwen/Qwen-AgentWorld-35B-A3B",
      "revision": "60d2b0434a53d2e62a7c00a489586815d94ebffb",
      "access": "local BF16 safetensors, read only",
      "path": "$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb"
     },
     "reference": {
      "repository": "Qwen/Qwen3.6-35B-A3B",
      "revision": "345d467b117d1fd5eda9b879a5988de9ae5f47a7",
      "access": "HTTP byte range, never stored",
      "arch_json": "analysis/phase4/architectures/Qwen__Qwen3.6-35B-A3B.arch.json",
      "arch_json_sha256": "0d806516520db78c4fa76d312bfaf15c927d77b59aaad91cdc75c1134ffc3048"
     }
    }
   },
   "out": "models/phase4/t1/c8/model.gguf",
   "jns": "models/phase4/t1/c8/model.jns",
   "expected_gguf_bytes": 24708848800
  },
  "T1a_lam0.5": {
   "gguf_patch_spec": {
    "base": "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf",
    "base_sha256": "17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5",
    "ops": [
     {
      "layer": 30,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 0.5
     },
     {
      "layer": 31,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 0.5
     },
     {
      "layer": 32,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 0.5
     },
     {
      "layer": 33,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 0.5
     },
     {
      "layer": 34,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 0.5
     },
     {
      "layer": 35,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 0.5
     },
     {
      "layer": 36,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 0.5
     },
     {
      "layer": 37,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 0.5
     },
     {
      "layer": 38,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 0.5
     },
     {
      "layer": 39,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 0.5
     }
    ],
    "sources": {
     "donor": {
      "repository": "Qwen/Qwen-AgentWorld-35B-A3B",
      "revision": "60d2b0434a53d2e62a7c00a489586815d94ebffb",
      "access": "local BF16 safetensors, read only",
      "path": "$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb"
     },
     "reference": {
      "repository": "Qwen/Qwen3.6-35B-A3B",
      "revision": "345d467b117d1fd5eda9b879a5988de9ae5f47a7",
      "access": "HTTP byte range, never stored",
      "arch_json": "analysis/phase4/architectures/Qwen__Qwen3.6-35B-A3B.arch.json",
      "arch_json_sha256": "0d806516520db78c4fa76d312bfaf15c927d77b59aaad91cdc75c1134ffc3048"
     }
    }
   },
   "out": "models/phase4/t1/t1a_l050/model.gguf",
   "jns": "models/phase4/t1/t1a_l050/model.jns",
   "expected_gguf_bytes": 24708848800
  },
  "T1a_lam1.0": {
   "gguf_patch_spec": {
    "base": "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf",
    "base_sha256": "17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5",
    "ops": [
     {
      "layer": 30,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 1.0
     },
     {
      "layer": 31,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 1.0
     },
     {
      "layer": 32,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 1.0
     },
     {
      "layer": 33,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 1.0
     },
     {
      "layer": 34,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 1.0
     },
     {
      "layer": 35,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 1.0
     },
     {
      "layer": 36,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 1.0
     },
     {
      "layer": 37,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 1.0
     },
     {
      "layer": 38,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 1.0
     },
     {
      "layer": 39,
      "mode": "delta",
      "target_type": "Q8_0",
      "matrices": [
       "gate",
       "up",
       "down"
      ],
      "experts": "all",
      "lam": 1.0
     }
    ],
    "sources": {
     "donor": {
      "repository": "Qwen/Qwen-AgentWorld-35B-A3B",
      "revision": "60d2b0434a53d2e62a7c00a489586815d94ebffb",
      "access": "local BF16 safetensors, read only",
      "path": "$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb"
     },
     "reference": {
      "repository": "Qwen/Qwen3.6-35B-A3B",
      "revision": "345d467b117d1fd5eda9b879a5988de9ae5f47a7",
      "access": "HTTP byte range, never stored",
      "arch_json": "analysis/phase4/architectures/Qwen__Qwen3.6-35B-A3B.arch.json",
      "arch_json_sha256": "0d806516520db78c4fa76d312bfaf15c927d77b59aaad91cdc75c1134ffc3048"
     }
    }
   },
   "out": "models/phase4/t1/t1a_l100/model.gguf",
   "jns": "models/phase4/t1/t1a_l100/model.jns",
   "expected_gguf_bytes": 24708848800
  }
 },
 "acceptance": {
  "all": [
   "gguf_patch.verify ok",
   "703 unchanged tensors sha256 == base_identity",
   "30 rewritten tensors type Q8_0",
   "output bytes == expected_gguf_bytes",
   "jns_check ok",
   "gguf2jns of output written once, sha256 recorded"
  ],
  "C8": [
   "sampled experts (16 per layer, fixed indices (37*L + 16*k) mod 256, k=0..15): drift ||deq(out)-deq(base)||/||deq(base)|| <= 0.01 per matrix"
  ],
  "T1a": [
   "sampled experts as for C8: out bytes == Q8_0(deq(base)+lam*(donor-reference)) recomputed independently (sha256 equal)",
   "landed change vs lam*Delta: retention in [0.99, 1.01]; cos >= 0.94 (lam 0.5) / >= 0.98 (lam 1.0) per sampled matrix"
  ]
 }
}
```
