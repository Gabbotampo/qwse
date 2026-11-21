# Phase 4 — reason-dev native dependency manifest (2026-11-21)

**How it was made: statically only.** Sources:
- `readelf -d -W -h -l` (static ELF reader);
- `sha256sum` of the files' bytes;
- `git` on `tools/llama.cpp`;
- `ldconfig -p` (the loader cache listing);
- `pacman -Qoq` (package ownership).

**Not done:** `llama-tokenize` and the libraries were **not executed** (no `ldd`, `--help` or `--version`). No model
file was opened.

**Files:**
- generator: `scripts/reason_dev_native_manifest.py` (`build`, `check`);
- manifest: `phase4/specs/reason_dev_native_deps.json`, schema `qwse-reason-dev-native-deps/1`, sha256
  `471ea548a9f007b92400d439a683742a8c74ac57f28443ed40501bde9886967a`;
- **freeze:** `FROZEN_reason-dev-native-v1.sha256` (manifest, binary, six real library files).
- The manifest file stays local, as the exporter publishes no `phase4/specs/`; its content is reproduced in full below.

## 1. Provenance

- Built in `tools/llama.cpp` at commit **`d18ef2556cbba9dfd90e8d19f39941e9b82cc1bd`**, working tree clean.
- The build artefacts are untracked. This manifest is their freeze: the existing, verified versions, not updated.

## 2. Binary

| field | value |
|---|---|
| file | `tools/llama.cpp/build/bin/llama-tokenize` |
| size | 42 216 bytes |
| sha256 | `f450dcdf886ded5faffbc6c94681c67a0b4748d6115c8c6b7420134aa81d5f90` |
| format | ELF64, Advanced Micro Devices X86-64, type DYN (PIE) |
| interpreter | `/lib64/ld-linux-x86-64.so.2` |
| DT_NEEDED | `libllama-common.so.0`, `libllama.so.0`, `libggml.so.0`, `libggml-cpu.so.0`, `libggml-vulkan.so.0`, `libggml-base.so.0`, `libstdc++.so.6`, `libm.so.6`, `libgcc_s.so.1`, `libc.so.6` |
| DT_RUNPATH | `/home/<user>/Progetti/QWSE/tools/llama.cpp/build/bin:` (absolute, inside the repository; trailing empty entry) |
| DT_RPATH | none |

## 3. The six project libraries

These form the transitive closure over DT_NEEDED inside `build/bin`: **exactly six**, as expected. Each `.so.0` is a
symlink to the versioned real file.

| SONAME | real file | version | size | sha256 | DT_NEEDED | RUNPATH |
|---|---|---|---:|---|---|---|
| `libllama-common.so.0` | `libllama-common.so.0.8.0` | 0.8.0 | 7 099 752 | `567b4bbb38c927b20df8acad60da4ac0a886bd7331ccee9c4705fed70b7306f9` | libllama, libssl.so.3, libcrypto.so.3, libggml, libggml-cpu, libggml-vulkan, libggml-base, libstdc++, libm, libgcc_s, libc, ld-linux | repo `build/bin` |
| `libllama.so.0` | `libllama.so.0.8.0` | 0.8.0 | 5 370 328 | `8212829b51030fcf25904f42d02074c8e38ef9e34cf161ac0117e9c0ef1142ec` | libggml, libggml-cpu, libggml-vulkan, libggml-base, libstdc++, libm, libgcc_s, libc, ld-linux | repo `build/bin` |
| `libggml.so.0` | `libggml.so.0.28.0` | 0.28.0 | 55 320 | `9534955aa43416370d876c2dcefdc9257ee9853f69e130e077c7060e1cf93473` | libggml-cpu, libggml-vulkan, libggml-base, libstdc++, libm, libgcc_s, libc | repo `build/bin` |
| `libggml-cpu.so.0` | `libggml-cpu.so.0.28.0` | 0.28.0 | 1 447 056 | `1cff6b68b47fb58f5fe4082970b0ea499ef1ee69c4c910c2f83422f8e0f07ec4` | libggml-base, libgomp.so.1, libstdc++, libm, libgcc_s, libc, ld-linux | repo `build/bin` |
| `libggml-vulkan.so.0` | `libggml-vulkan.so.0.28.0` | 0.28.0 | 42 833 672 | `098cedd72e7c6342024b1ae5b00170f0720fe53d9e80c1fe4cb0087c71722523` | libggml-base, libvulkan.so.1, libstdc++, libm, libgcc_s, libc | repo `build/bin` |
| `libggml-base.so.0` | `libggml-base.so.0.28.0` | 0.28.0 | 959 648 | `ea04fcbe84b323c71124bba70c9951f6209994da18ab6a8e8946e26f60c5177b` | libgomp.so.1, libstdc++, libm, libgcc_s, libc | none |

## 4. System libraries (resolved by the loader cache; read-only from the system in the sandbox)

These are recorded for drift detection, not copied. Hashes are given to 16 digits here; the manifest holds them in
full.

| library | resolved | package | sha256 (first 16) |
|---|---|---|---|
| ld-linux-x86-64.so.2 | /usr/lib/ld-linux-x86-64.so.2 | glibc | 0460a979877b7d7c |
| libc.so.6 | /usr/lib/libc.so.6 | glibc | 5884f2c5fdfcfca4 |
| libcrypto.so.3 | /usr/lib/libcrypto.so.3 | openssl-3 | ef6e009f068b4da7 |
| libgcc_s.so.1 | /usr/lib/libgcc_s.so.1 | libgcc | e618cb9c90c2eb3a |
| libgomp.so.1 | /usr/lib/libgomp.so.1 | libgomp | d6c6309ee83dbe9b |
| libm.so.6 | /usr/lib/libm.so.6 | glibc | 05ce19136f2bbf9c |
| libssl.so.3 | /usr/lib/libssl.so.3 | openssl-3 | 94f00a493cf8aee3 |
| libstdc++.so.6 | /usr/lib/libstdc++.so.6 | libstdc++ | f5fc7380f2ae46fa |
| libvulkan.so.1 | /usr/lib/libvulkan.so.1 | vulkan-icd-loader | 22afcdef45c93ca9 |

## 5. RUNPATH handling (static reasoning, no execution)

**glibc loader rule.** For each DT_NEEDED, the search order is:
1. DT_RPATH, used only if the object has **no** DT_RUNPATH;
2. `LD_LIBRARY_PATH`;
3. DT_RUNPATH;
4. `ld.so.cache`;
5. the default directories.

Every object here has DT_RUNPATH or no path at all, and none has DT_RPATH. So `LD_LIBRARY_PATH` is searched
**before** the absolute repository RUNPATH, for the binary and for every library's own dependencies.

**Both options, used together (`qwse_sandbox`):**
- **A.** `LD_LIBRARY_PATH = <workspace>/tools/llama.cpp/build/bin`, holding byte-identical copies of the six
  libraries under their SONAME names, plus the binary.
- **B.** The same private directory bound **read-only at the absolute RUNPATH path** inside the hidden repository.
  Only those seven files are visible there: no other repository file, no symlink to the repository. The binary is
  not modified.
- The trailing empty RUNPATH entry (the current directory) is never reached, because every project library is found
  first.

**Verified:**
- the closure is complete (all NEEDED are either among the six or system libraries);
- the private copies are identical, with independent inodes;
- the synthetic run sees only the private files at the RUNPATH path, and gets `LD_LIBRARY_PATH` pointing to the
  workspace copy.

**Not verified (needs an authorised execution):**
- that the real loader resolves exactly as reasoned;
- that the binary opens nothing else, e.g. Vulkan ICD files.

## 6. gguf-py and NumPy

- **gguf-py:** 12 files of `tools/llama.cpp-p3/gguf-py/gguf/`: `__init__`, `constants`, `gguf`, `gguf_reader`,
  `gguf_writer`, `lazy`, `metadata`, `py.typed`, `quants`, `tensor_mapping`, `utility`, `vocab`.
  - Each is identical to its blob at the clean `llama.cpp-p3` HEAD `2bcfeb9fb` (authority `git:llama.cpp-p3@…`).
  - `scripts/` and `__pycache__` are excluded.
  - Its imports, read statically: `numpy`, and `yaml` through `metadata.py`. `requests` only inside functions;
    `mistral_common` optional, in a try block.
- **NumPy 2.5.4** (905 files including `numpy.libs/`) and **PyYAML 6.0.3** (19 files including `_yaml`): copied from
  the project's `.venv`.
  - Every file is checked against the distribution's pip `RECORD` hash.
  - Files under the package directory that are absent from `RECORD` would refuse the copy; none were found.
  - No installation and no update.
- **Not imported or executed in this session.** The isolation probe only *locates* them (`find_spec`, the
  `locate_only` list); unlike psutil and requests, it does not import them.
