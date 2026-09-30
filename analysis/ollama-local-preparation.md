# Ollama local runtime preparation and verification

Date: 2026-09-22. Current write scope: `.runtime/ollama/`, this report, and the explicitly authorized exception for `~/.ollama/id_ed25519` and `~/.ollama/id_ed25519.pub`. No global installation, HOME override, system service, or other host configuration write was authorized or performed.

Status: **ready for local embedding integration**. The user authorized continuing after the two identity-file exceptions were explained. Official Ollama v0.34.2 is now running on `127.0.0.1:11434`, cloud features are disabled, native `bge-m3:latest` installation succeeded, and two real Chinese synthetic embedding checks passed. This subtask does not establish WeKnora ingestion/retrieval or Codex MCP acceptance; the Owner handles those separately.

## Current runtime and completed acceptance

| Item | Verified value |
| --- | --- |
| API/version | `http://127.0.0.1:11434`; `/api/version` returned `0.34.2` |
| Server PID | `47845`, running at the final snapshot |
| Server listener | `127.0.0.1:11434`, IPv4 only |
| Loaded helper | PID `48347`, listening on `127.0.0.1:62222` at the snapshot; helper PID/port are transient |
| Cloud policy | `OLLAMA_NO_CLOUD=1`; server log confirms `Ollama cloud disabled: true` |
| Model | `bge-m3:latest` |
| Full native manifest digest | `7907646426070047a77226ac3e684fbbe8410524f7b4a74d02837e43f2146bab` |
| Executable | `/Users/code/zhishiku2.0/.runtime/ollama/v0.34.2/ollama` |
| Start script | `/Users/code/zhishiku2.0/.runtime/ollama/serve-local.sh` |
| Model store | `/Users/code/zhishiku2.0/.runtime/ollama/models` |
| Temporary directory | `/Users/code/zhishiku2.0/.runtime/ollama/tmp` |
| llama.cpp cache | `/Users/code/zhishiku2.0/.runtime/ollama/cache/llama.cpp` |
| Helper config root | `/Users/code/zhishiku2.0/.runtime/ollama/config` |
| Log | `/Users/code/zhishiku2.0/.runtime/ollama/logs/server.log` |
| Current server PID record | `/Users/code/zhishiku2.0/.runtime/ollama/server.pid` |

Before startup, a loopback bind check confirmed 11434 was free, and neither identity file existed. Only those two files were initialized outside the project; their contents were not read or printed. Metadata checks show both files are mode `0600` and the application's `~/.ollama` directory contains only those two entries. No GUI app, login item, system service, or PATH/HOME change was made.

`lsof -nP -a -p 47845,48347 -iTCP -sTCP:LISTEN` confirmed that the server and observed helper TCP listeners are both on `127.0.0.1`. The start script applies the environment listed in the earlier audit below, including the project model/cache/temp/config paths, `OLLAMA_NO_CLOUD=1`, `OLLAMA_DEBUG_LOG_REQUESTS=0`, `OLLAMA_MAX_LOADED_MODELS=1`, and `OLLAMA_NUM_PARALLEL=1`. HOME and PATH remain unchanged. Application stdout/stderr were redirected into the project log with mode `0600`.

To stop the currently verified server, first confirm PID 47845 still identifies the project Ollama process, then send `kill -TERM 47845`. Ollama's termination handler closes its listener and unloads child runners. Do not trust this PID after a restart. For a later foreground restart, after checking 11434 is free:

```sh
/bin/sh /Users/code/zhishiku2.0/.runtime/ollama/serve-local.sh \
  >>/Users/code/zhishiku2.0/.runtime/ollama/logs/server.log 2>&1
```

Installation and verification commands/results:

1. Formal `POST /api/blobs/sha256:daec91ffb5dd0c27411bd71f29932917c49cf529a641d0168496c3a501e3062c` imported the already-verified local file. Result: **HTTP 201**, **1,157,671,200 bytes** uploaded locally, **1.337 seconds**. The native handler independently validates the content digest.
2. Native `POST /api/pull` for `bge-m3:latest` returned **HTTP 200**, ended with `status: success`, and took **13.261 seconds**. The large model layer was an immediate cache hit; only the small config/license and manifest needed registry transfer. There was no native-pull failure or retry.
3. `python3 .runtime/ollama/validate-embedding.py` exited **0**. It checked the server version, successful pull, native `/api/tags` digest, installed manifest SHA256, and a real `/api/embed` response. Both the API digest and SHA256 of `models/manifests/registry.ollama.ai/library/bge-m3/latest` exactly match the pinned complete digest above.

Synthetic Chinese inputs:

- 蓝色盒子放在测试仓库里。
- 这是一条本地向量验证用的合成句子。

| Numeric check | Input 1 | Input 2 |
| --- | --- | --- |
| Dimensions | 1024 | 1024 |
| Every value finite | Yes | Yes |
| Nonzero values | 1024 | 1024 |
| L2 norm | 0.9999995951 | 0.9999998517 |

The vectors differed. First-call wall time was **2.165 seconds**; API total duration was **2.164 seconds**, including **2.036 seconds** of loading; prompt evaluation counted **24 tokens**. `/api/ps` reported the loaded model with `size=673049476`, `size_vram=673049476`, and `context_length=4096`. These are runtime measurements, distinct from the original model blob's 1,157,671,200-byte disk size. Only synthetic inputs were submitted by this subtask. Inference used the local service; registry requests concerned public model artifacts, not business text.

Current directory usage after native installation: **4,168,652 KiB** (approximately **4.0 GiB**) under `.runtime/ollama`, of which the native model store is **1,144,368 KiB** (approximately **1.1 GiB**). This includes the original verified download, retained prefix/range files, native model copy, runtime archive/extraction, and source evidence. No download/range files were removed.

Evidence under `.runtime/ollama/evidence/`: `runtime-start.json`, `runtime-final-state.json`, `api-version.json`, `bge-m3-blob-import-transfer.txt`, `bge-m3-native-pull-transfer.txt`, `bge-m3-native-pull.ndjson`, `native-model-digest.json`, `native-model-tags.json`, `embedding-validation-request.json`, `embedding-validation-response.json`, `embedding-validation-summary.json`, and `native-model-ps.json`.

Limits: this verifies model installation and real dense-vector dimensions/basic numeric validity, not retrieval relevance, long inputs, batch throughput, WeKnora permissions, or downstream MCP behavior. macOS/GPU-driver internal operating-system caches were not runtime-traced. No WeKnora files, database records, `.codex` configuration, or Owner checkpoint were modified by this subtask.

## Historical preparation and source audit

The sections below record the earlier preparation checkpoints before the identity-path exception was authorized. Their blocked/not-started/not-installed statements describe that earlier phase; the current state is the verified running service above. Package/model digests, source findings, and download-failure evidence remain applicable.

## Verified version and storage boundary

- The official latest stable release is [v0.34.2](https://github.com/ollama/ollama/releases/tag/v0.34.2), published `2026-09-15T21:21:07Z`. Its source tree SHA is `dfabde4539e42ba1e1eab50a3a50b88aea7958a0`.
- The official standalone macOS archive is [ollama-darwin.tgz](https://github.com/ollama/ollama/releases/download/v0.34.2/ollama-darwin.tgz), 158,526,160 bytes. Download completed. Local `shasum -a 256` returned `f33b2a5aa59bc6c961ed3ec23ba9dc646ca6d99ced8d2a0d46eb3a522167dd3f`, matching the release asset digest. The archive is `.runtime/ollama/downloads/ollama-darwin-v0.34.2.tgz` and is extracted under `.runtime/ollama/v0.34.2/`. `file` confirmed its `ollama` and `llama-server` executables are universal Mach-O with arm64 support. Neither was executed. The package-only preparation footprint was approximately 653 MiB before source evidence and model downloads; current total usage is recorded below.
- [Pinned cmd/cmd.go](https://github.com/ollama/ollama/blob/v0.34.2/cmd/cmd.go#L2093) calls `initializeKeypair()` unconditionally before opening the listener. It uses `os.UserHomeDir()` and hardcodes `~/.ollama/id_ed25519` and `~/.ollama/id_ed25519.pub`. There is no key-path override and `OLLAMA_NO_CLOUD` does not bypass this call.
- [Pinned envconfig/config.go](https://github.com/ollama/ollama/blob/v0.34.2/envconfig/config.go#L111) and the [official FAQ](https://docs.ollama.com/faq) support model relocation with `OLLAMA_MODELS`, a loopback listener with `OLLAMA_HOST`, and cloud disabling with `OLLAMA_NO_CLOUD=1`. These do not relocate identity keys. CLI stdout/stderr can be redirected to project log files.
- Preflight command `lsof -nP -iTCP:11434 -sTCP:LISTEN` returned no output, exit 1: no listener was present at that time. There is no runtime PID or stop command because the service was not started.

## BGE-M3 manifest evidence

The public [official registry manifest](https://registry.ollama.ai/v2/library/bge-m3/manifests/latest) was read. Its content SHA256 is `7907646426070047a77226ac3e684fbbe8410524f7b4a74d02837e43f2146bab`. The large model layer is downloaded and verified below; model installation, including the native manifest/config/license setup, has not run.

- Model: `sha256:daec91ffb5dd0c27411bd71f29932917c49cf529a641d0168496c3a501e3062c`, 1,157,671,200 bytes.
- License: `sha256:a406579cd136771c705c521db86ca7d60a6f3de7c9b5460e6193a2df27861bde`, 1,068 bytes.
- Config: `sha256:0c4c9c2a325fb1cdafec606e6809cb745f1cb26a6d919994400d27372303e276`, 337 bytes.

## Next action and minimum alternative

Owner must resolve the runtime boundary before a native `serve` command can run. A candidate satisfying the present host-path constraint is the official Linux container with container `/root/.ollama` bind-mounted to the project. This preserves the host HOME and avoids host `~/.ollama`, but requires an available, authorized Docker/Podman runtime. GPU passthrough is unavailable in Docker Desktop on macOS, so embedding would use CPU.

Downloading the archive or reading the manifest is insufficient for readiness. A real embedding request must succeed with verified dimensions and nonzero finite values. No fake vectors may substitute for that check.

Evidence is in `.runtime/ollama/evidence/`: `release-latest.json`, `source-tree.json`, `cmd.go`, `envconfig.go`, `bge-m3-manifest.json`, and manifest response headers.

## Follow-up: exact native CLI/API write paths

This is a source-level audit, not an executed runtime trace. It covers the v0.34.2 standalone CLI `serve`, `pull bge-m3:latest`, and HTTP `/api/embed` or noninteractive `run bge-m3:latest "text"`. No Ollama executable was run. The fixed Ollama source archive is saved at `evidence/source-v0.34.2.tgz` (SHA256 `ad236593602d037bf88aae43b75f44531e5fd0c68b7be132a42592096890b8ed`). Ollama pins its llama.cpp helper to `b10969`; the relevant upstream `common.cpp`, `arg.cpp`, and `server.cpp` are saved at `evidence/llama-b10969/`.

| Area | Exact behavior for this scope | Relevant pinned source |
| --- | --- | --- |
| Identity | `serve` initializes the two hardcoded host key files; this remains the required exception. Registry authentication subsequently reads the private key. | `cmd/cmd.go:2093`, `auth/auth.go:21` |
| Model files | Manifest, blob, partial-download, GGUF metadata, and split-model temporary files are within `OLLAMA_MODELS`. | `manifest/paths.go:29`, `server/download.go:222`, `server/gguf_metadata.go:109`, `llm/model_split.go:93` |
| Recommendation cache | Startup reads `~/.ollama/cache/model-recommendations.json` if present. With `OLLAMA_NO_CLOUD=1`, refresh returns before the remote request and before persisting a snapshot, so it does not create/update this file. | `server/model_recommendations.go:151`, `:188`, `:268`, `:309` |
| Show cache | Local `/api/show` cache is process memory only; it does not persist under `~/.ollama/cache/show`. | `server/model_show_cache.go:47` |
| Server configuration | `~/.ollama/server.json` is read for status/cloud policy; these paths do not write or migrate it. | `envconfig/config.go:392` |
| CLI config | `~/.ollama/config.json` writes/migration belong to welcome, interactive selection, and launch flows. Direct `serve`, explicit `pull`, and explicit embedding do not call those flows. | `cmd/config/config.go:99`, `cmd/cmd.go:2318`, `:2383` |
| History | `serve`, `pull`, HTTP embed, and the explicit embedding branch do not instantiate readline. Do not launch the generic interactive CLI: `readline.New()` creates `~/.ollama/history` before `OLLAMA_NOHISTORY` is applied, so that variable alone is insufficient to prevent file creation. | `readline/history.go:40`, `cmd/interactive.go:116`, `cmd/cmd.go:953` |
| Server/runner logs | Standalone server logs go to stderr; llama-server stdout/stderr are captured by the parent and ultimately sent to the same stream. Redirect both CLI streams to a project log file. | `server/routes.go:1939`, `llm/llama_server.go:424`, `:919` |
| Request debug logs | Disabled with `OLLAMA_DEBUG_LOG_REQUESTS=0`. If enabled, Go creates a directory under its temporary directory; `TMPDIR` relocates that directory. The embed route does not use this request logger. | `server/inference_request_log.go:24`, `server/routes.go:1899` |
| Internal Codex proxy | A handler is constructed at startup but opens no log file then. Requests through the unrelated Codex proxy route can create `~/.ollama/logs/codex-proxy.log`; the scoped pull/embed/version/tags endpoints do not enter it. Do not use this route or `ollama launch`. | `server/codex_proxy.go:20`, `internal/proxy/codex_desktop.go:94`, `:500` |
| App updater/global service | The standalone main invokes CLI only. This does not run the GUI updater, install login items, or create app-server logs. CLI auto-start checks require an executable symlink into an Ollama.app; the directly extracted project binary does not match. | `main.go:12`, `cmd/start_darwin.go:16` |
| llama.cpp helper cache/config | Set `LLAMA_CACHE` explicitly: otherwise macOS helper cache defaults to `~/Library/Caches/llama.cpp`. Set `XDG_CONFIG_HOME` explicitly to isolate helper config reads from `~/.config/llama.cpp/config.ini`. A system `/etc/llama.cpp/config.ini` is also read if present; it was checked and is absent. | [common.cpp at b10969](https://github.com/ggml-org/llama.cpp/blob/b10969/common/common.cpp#L1019), [arg.cpp at b10969](https://github.com/ggml-org/llama.cpp/blob/b10969/common/arg.cpp#L718) |

The current inherited environment has no `OLLAMA_*`, `LLAMA_*`, `GGML_*`, `MLX_*`, or `XDG_*` variable names; it has `TMPDIR`. No environment values or credentials were printed. If starting in a later environment, recheck relevant inherited settings because llama.cpp accepts environment-controlled log files and config.

Conditional command specification (not executed; waits for the Owner's resolution of the two-key exception). Create the referenced project directories before use. Keep HOME and PATH unchanged and use the absolute executable path:

```sh
cd /Users/code/zhishiku2.0/.runtime/ollama
env \
  OLLAMA_HOST=127.0.0.1:11434 \
  OLLAMA_MODELS=/Users/code/zhishiku2.0/.runtime/ollama/models \
  OLLAMA_NO_CLOUD=1 \
  OLLAMA_DEBUG_LOG_REQUESTS=0 \
  OLLAMA_NOHISTORY=1 \
  OLLAMA_MAX_LOADED_MODELS=1 \
  OLLAMA_NUM_PARALLEL=1 \
  TMPDIR=/Users/code/zhishiku2.0/.runtime/ollama/tmp \
  LLAMA_CACHE=/Users/code/zhishiku2.0/.runtime/ollama/cache/llama.cpp \
  XDG_CONFIG_HOME=/Users/code/zhishiku2.0/.runtime/ollama/config \
  /Users/code/zhishiku2.0/.runtime/ollama/v0.34.2/ollama serve \
  >>/Users/code/zhishiku2.0/.runtime/ollama/logs/server.log 2>&1
```

`llama-server` and runtime libraries must remain colocated with `ollama` under `v0.34.2`; the macOS official package layout is explicitly supported by `llm/llama_binary.go:82`. The server passes the helper an absolute project model path, `--host 127.0.0.1`, `--offline`, and `--no-webui`; helper processes inherit the scoped cache/temp environment. Use HTTP for `/api/pull` and `/api/embed` to avoid any interactive frontend path.

Within the audited application paths and these conditions, no additional mandatory host-home file write was found beyond the two key files. This statement does not claim that macOS system facilities or GPU driver internals never maintain their own operating-system caches; those were not runtime-traced. Service readiness, actual key creation, model installation, and embedding correctness remain unverified.

## Authorized model download checkpoint

The Owner authorized downloading the already-pinned public BGE-M3 model blob while the service-path choice remains pending. The immutable source is [the official digest-addressed registry blob](https://registry.ollama.ai/v2/library/bge-m3/blobs/sha256:daec91ffb5dd0c27411bd71f29932917c49cf529a641d0168496c3a501e3062c).

The first curl transfer failed before creating a partial file with HTTP/2 framing error (exit 16). The failure metrics remain in `evidence/bge-m3-download-http2-failed.txt`. A subsequent HTTP/1.1 HEAD request succeeded with HTTP 200 and `Content-Length: 1157671200`; its response headers are in `evidence/bge-m3-http1-headers.txt`. The changed HTTP/1.1 single-connection transfer made progress but was slow. A one-byte range probe then verified HTTP 206, exact `Content-Range: bytes 0-0/1157671200`, `Content-Length: 1`, and `Accept-Ranges: bytes`.

The Owner authorized at most four parallel ranges. The single curl process PID 41789 was deliberately stopped with SIGINT (exit 130), preserving 30,785,536 bytes in `downloads/bge-m3-daec91ffb5dd.gguf.partial`. The four-range downloader reused that entire prefix and downloaded only the remaining nonoverlapping ranges. Downloader PID **42526 has exited**; tool session **98362 completed with exit 0**. A final `ps -p 42526 -o pid=,stat=,comm=` returned no output, exit 1. Progress/completion log: `evidence/bge-m3-range-download.log`; range boundaries and prefix size: `downloads/bge-m3-range-job.json`. `downloads/bge-m3-download.pid` is retained as a historical record, not a live-process assertion.

Recovery command, only after confirming the previous PID has exited:

```sh
python3 /Users/code/zhishiku2.0/.runtime/ollama/downloads/download_bge_m3.py
```

The script resumes existing part bytes, requires exact HTTP 206 ranges and response lengths, retains partial data on failure, and verifies the entire assembled SHA256 before renaming to `downloads/bge-m3-daec91ffb5dd.gguf`. It does not retry failed range requests automatically. Successful verification is recorded in `evidence/bge-m3-download-result.json`.

Final downloaded artifact:

- Absolute path: `/Users/code/zhishiku2.0/.runtime/ollama/downloads/bge-m3-daec91ffb5dd.gguf`.
- Actual size: **1,157,671,200 bytes**, matching the pinned official manifest.
- Actual SHA256: **`daec91ffb5dd0c27411bd71f29932917c49cf529a641d0168496c3a501e3062c`**, matching the pinned official manifest.
- Verification: downloader whole-file SHA256 passed, and a separate `shasum -a 256` command returned the same digest with exit 0. `stat -f 'size_bytes=%z'` returned the exact size above.
- Task directory disk usage at completion: `du -sk .runtime/ollama` returned **3,024,164 KiB** (approximately **2.9 GiB**). Downloads occupy approximately 2.3 GiB, including the final model plus the retained resumable prefix/range parts and runtime archive. Source/release evidence occupies approximately 75 MiB. No temporary range files were removed.
- This is a verified downloaded model blob, **not an installed or operational embedding model**. No service, identity-key creation, native pull/import, or embedding inference ran.

### Reusing the downloaded blob through the native API

Source inspection confirms a supported route that avoids another network download of the model layer, after the service is authorized and running:

1. POST the verified local file to `/api/blobs/sha256:daec91ffb5dd0c27411bd71f29932917c49cf529a641d0168496c3a501e3062c`. The official `CreateBlobHandler` hashes incoming content and checks that the hash matches the URL digest (`server/routes.go:1702`, `manifest/layer.go:28`). This makes a local copy in the configured model store.
2. Perform native `/api/pull` for `bge-m3:latest`. When the manifest still references the same model digest, `downloadBlob` detects the stored file and returns a cache hit without transferring that blob (`server/download.go:476`). The small config/license blobs and manifest still need native installation. Compare the resulting complete model manifest digest with the pinned evidence.
3. Complete model installation and a real embedding check before reporting readiness. The pinned 1.2 GB file alone is not an installed model.

The native pull path skips rehashing existing cache hits (`server/images.go:1084`), which makes both this task's SHA256 verification and the import route's hash check material. Do not blindly copy an unchecked file into `models/blobs`. Also do not seed an unreferenced blob before a normally configured startup: startup pruning may remove it. Import after startup, then pull in the same running service session.
