# Ecosystem digest — 2026-11-30

Every-48h cloud-side research + maintenance sweep.
Baseline: `origin/main` (sha `b7d82d1`). Branch:
`claude/ecosystem-digest-2026-11-30`.

## Delivery notes

- **Previous digest merged.** The 2026-10-16 digest landed cleanly;
  this run starts from a clean slate.
- **Routine health.** `tools/upgrade_research.py` is still present
  and `--dry-run` executes cleanly (`4 proposals from 5 backends`,
  78 methods in scope, ISO week `2026-W49`). No skeleton draft
  needed this run. The dry-run's own weekly artefacts
  (`_dev_docs/upgrade_research/2026-W49.md` + `.json`) are included
  in this branch.
- **Egress still proxy-walled.** Cloud sandbox's HTTPS proxy still
  blocks `huggingface.co` / `civitai.com` from the
  `backend_huggingface` / `backend_civitai` paths of
  `tools/upgrade_research.py` — Hugging-Face MCP (`hf_fs`,
  `hub_repo_details`) is the live path this run uses. Budget: **4
  HF MCP calls** of the ~25 soft budget; no WebSearch/WebFetch.
- **Gmail / Google-Drive MCP** — not called this run; the digest is
  delivered as the PR itself.
- **`.githooks/leak-patterns` CI check** — not re-run from cloud
  this sweep (no diff candidates); carrying over from 2026-10-16's
  pass.
- **`tests/`** — `python3.13 -m pytest tests/` → **57 passed in
  8.19s**. No regressions from the Tier 1 edits below.

## Tier 1 — fixes applied in this commit

Every finding here is a **safe, mechanical, in-repo change** whose
fix is in this branch and whose regression suite passes.

### T1-a `README.md`: front-page status is one month stale

`📣 Status — October 2026` on the hero banner. Today is 2026-11-30.
Bumped to `📣 Status — November 2026`. News/Focus/Next copy left
as-is — all past-tense "landed" items (installer self-healing, LM
Studio prompt enhancement, mirror sync, DaVinci Resolve in-test)
remain accurate this month. Diff:

```diff
-<strong>📣 Status — October 2026</strong>
+<strong>📣 Status — November 2026</strong>
```

### T1-b `architectures.py` docstring: date + enumeration drift

Both copies of `architectures.py`
(`comfyui-spellcaster/spellcaster_core/` and
`plugins/gimp/comfyui-connector/spellcaster_core/`) carried the
module-level `SUPPORTED ARCHITECTURES (as of October 2026):` block
listing 21 fully-registered + 6 stubs (**27 total**), while the
registry now holds **29 fully-registered** (one `my_custom_model`
test-only entry excluded) + 6 stubs after the October through
November churn:

- Image additions (fully-registered): `flux2dev`, `flux3klein`,
  `krea2`, `qwen_image`. Each was present in the source as of the
  10-16 digest but omitted from the enumeration under "Image".
- Video additions (fully-registered): `minimax_h3`, `skyreels`,
  `longcat`. All three have explicit `registered=True` _reg()
  calls at lines 1336 / 1354 / 1371.
- Other additions (fully-registered): `aurasr` (AuraSR v2 4x GAN
  super-resolution, `registered=True` at line 1383).

The 2026-10-16 digest ran the exact same shape of fix for the
September → October drift; I'm doing the November one on the same
pattern — docstring-only, registry is still source-of-truth, no
behaviour change. Verified with:

```
python3.13 -c "from spellcaster_core import architectures as a;
print(len([k for k,v in a.ARCHITECTURES.items() if v.registered]))"
# 30 — i.e. 29 standard archs + 1 custom (my_custom_model)
```

Diff highlights (full change is in this commit):

```diff
-SUPPORTED ARCHITECTURES (as of October 2026):
+SUPPORTED ARCHITECTURES (as of November 2026):
   Image (fully-registered):
     - ...
     - flux2klein: Flux 2 Klein ...
+    - flux2dev: Flux 2 Dev (20 steps, Mistral-3-Small encoder, ...)
+    - flux3klein: Flux 3 Image Klein (Qwen3VL-4B flux3 encoder, ...)
+    - krea2: Krea 2 Turbo / Krea Edit (Qwen3VL-4B krea2 encoder, ...)
+    - qwen_image: Qwen Image Edit 2511 (Qwen 2.5 VL 7B encoder)
     - flux_kontext: Flux with edit instructions (experimental, ...)
   Video (fully-registered):
     - ...
     - mochi: Mochi 1 (separate loaders)
+    - minimax_h3: MiniMax H3 i2v/t2v at 720p (separate loaders, ...)
+    - skyreels: SkyReels (umt5_xxl text encoder, uni_pc sampler)
+    - longcat: LongCat (480p video gen/img2vid, 30 steps)
   Other (fully-registered):
     - ...
     - supir: SUPIR upscaler/restorer (separate loaders)
+    - aurasr: AuraSR v2 GAN-based 4x super-resolution (custom wrapper)
```

## Tier 2 — new-model / new-architecture integration (human call)

Trending model releases since the 10-16 digest that would plausibly
replace or extend a current Spellcaster surface. VRAM/quality/risk
calls are left to the operator — these are not auto-applied.

| Model | Date | Replaces / extends | VRAM (approx) | Risk | Tier |
|---|---|---|---|---|---|
| **`Lightricks/LTX-2.5`** (gated) | 2026-11-26 | `ltx` arch — Spellcaster currently binds `ltx-2.3-22b-distilled`; LTX-2.5 adds audio-to-video, text-to-audio, video-to-audio, multi-language; `tests/test_lane6_video_compat.py` still asserts the 2.3 filenames | ~22-30 GB depending on quant (same tier as 2.3-22b-distilled; gated repo — check license) | medium (new audio pipeline, gated download, scheduler/sampler unverified) | T2 |
| **`Wan-AI/Wan2.2-Animate-2-14B`** | 2026-08-09 | `wan` `video_animate` method — successor to Wan2.2-Animate-14B which Spellcaster currently uses. apache-2.0. | ~14-18 GB | medium (prompt-shape and attention changes expected; `WanAnimateToVideo` ComfyUI node assumes `Animate-14B` keys) | T2 |
| **`kandinskylab/Kandinsky-ImageSR-2.0`** | 2026-11-29 | Upscale stack — new MIT-licensed 4B super-resolution model; competes with SUPIR / SeedVR / AuraSR. diffusers `KandinskyImageSRPipeline`. | ~8 GB (4B params fp16) | medium (new pipeline class, no ComfyUI native node yet — would need a wrapper) | T2 |
| **`black-forest-labs/FLUX.2-klein-9B`** family (`-9B`, `-9b-fp8`, `-base-9B`, `-base-9b-fp8`) | 2026-11-19 | `flux2klein` arch — Spellcaster currently binds the **4B** base (`unet/A-Flux/flux-2-klein-base-4b-fp8.safetensors`); the 9B tier is a notable quality step-up. | ~18 GB fp8 / ~36 GB bf16 | high (VRAM jump; `installer/manifest.json:951` and `test_model_coverage.py:278` both pin the 4B filename — two-sided migration) | T2 |
| **`apple/DepthPro2`** | 2026-11-20 | `3D Normal Map` / IC-Light Relighting path (currently uses NormalCrafter) — v2 adds video depth and improved metric depth. license:other. | ~2-4 GB | low (depth-only; drop-in replacement feasible, but Spellcaster calls NormalCrafter as a specific ComfyUI node) | T2 |
| **`nvidia/Nemotron-Labs-Image-30B-A3B`** | 2026-11-25 | New text-to-image arch (`nemotron_h`, 30B MoE with 3B active) — NOT SDXL/Flux shape. Would be a fresh `_reg()` entry, not a replacement. nvidia-license (non-commercial likely). | ~15-20 GB (A3B active) | high (brand-new arch family, no ComfyUI node ecosystem, licensing not vetted) | T2 |

Non-image tier 2 that showed up trending but is **out of scope** for
Spellcaster image/video stacks: `thinkingmachines/Inkling-2-Mini`
and its GGUF quants (text-only LLM; could be considered later as a
candidate for the local-LLM prompt-enhancement slot that currently
uses LM Studio + a 4B local model, but that slot has a settled
default and isn't a research-driven swap).

Decision rows the operator should take:

1. **LTX 2.3 → LTX 2.5**: likely yes; gated repo check + a
   `tests/test_lane6_video_compat.py` refresh.
2. **Flux 2 Klein 4B → 9B**: quality vs VRAM tradeoff — probably a
   dual-register (keep 4B as `flux2klein`, add `flux2klein_9b` as a
   second arch key) rather than replace.
3. **Wan Animate v1 → v2**: run both side-by-side on a known
   dance-input before promoting; v2 is apache-2.0 so no license
   friction.
4. **Kandinsky-ImageSR-2.0** as a new entry in the Upscale stack:
   drafting a ComfyUI wrapper node is probably a Spark-side task.
5. **DepthPro2** / **Nemotron-Image-30B-A3B**: parked; no urgency.

## Tier 3 — local-action-queue (needs fleet access)

The cloud sandbox cannot reach Spark 1/2, Theo, Prometheus, antenna,
Hermes or the local `D:\LLM` store. The actions below are emitted as
a structured queue for a local operator / Hermes agent to consume.

```yaml
local_action_queue:
  - action: download_model_update
    target_repo: Lightricks/LTX-2.5
    target_host: unknown  # was spark2 for ltx-2.3 per prior notes
    reason: >
      LTX 2.5 supersedes the LTX 2.3 22B-distilled bundle currently
      pinned by tests/test_lane6_video_compat.py and the `ltx` arch
      reg. Gated repo — accept the license before fetching.
    command_hint: >
      huggingface-cli download Lightricks/LTX-2.5
      --local-dir /mnt/comfy/models/unet/ltx-2-5
      --include "*.safetensors" --exclude "*bf16*"
    risk: medium

  - action: evaluate_and_download
    target_repo: Wan-AI/Wan2.2-Animate-2-14B
    target_host: unknown
    reason: >
      Successor to Wan2.2-Animate-14B currently used by the `wan`
      video_animate method. apache-2.0. Run a dance-input A/B
      against the v1 weights before promoting.
    command_hint: >
      huggingface-cli download Wan-AI/Wan2.2-Animate-2-14B
      --local-dir /mnt/comfy/models/wan/animate2
    risk: medium

  - action: evaluate_and_download
    target_repo: kandinskylab/Kandinsky-ImageSR-2.0
    target_host: unknown
    reason: >
      New MIT-licensed 4B super-resolution; evaluate against SUPIR
      / SeedVR / AuraSR on standard restoration test set before
      wiring a Spellcaster arch entry.
    command_hint: >
      huggingface-cli download kandinskylab/Kandinsky-ImageSR-2.0
      --local-dir /mnt/comfy/models/upscale/kandinsky-imagesr-2
    risk: low

  - action: evaluate_download_or_defer
    target_repo: black-forest-labs/FLUX.2-klein-9b-fp8
    target_host: unknown  # was spark1 for the 4B Klein per prior notes
    reason: >
      9B tier of Flux 2 Klein — same arch family Spellcaster
      already supports (4B is the current default). Add as
      `flux2klein_9b` second entry; do NOT replace the 4B binding
      yet — installer/manifest.json:951 and
      tests/test_model_coverage.py:278 still pin the 4B filename.
    command_hint: >
      huggingface-cli download black-forest-labs/FLUX.2-klein-9b-fp8
      --local-dir /mnt/comfy/models/unet/A-Flux-9B
    risk: medium

  - action: defer_and_research
    target_repo: apple/DepthPro2
    target_host: unknown
    reason: >
      Depth v2 with video depth support — could replace NormalCrafter
      in the 3D Normal Map / IC-Light Relighting path, but
      Spellcaster calls NormalCrafter as a specific ComfyUI node;
      needs a wrapper before a swap is safe. Low urgency.
    command_hint: >
      # No fetch this cycle — park on the research queue.
    risk: low

  - action: defer
    target_repo: nvidia/Nemotron-Labs-Image-30B-A3B
    target_host: unknown
    reason: >
      Brand-new nemotron_h image arch (30B MoE, 3B active). No
      ComfyUI node ecosystem yet; license (nvidia-license) likely
      non-commercial. Revisit next cycle.
    command_hint: >
      # No fetch — license + ecosystem not ready.
    risk: high
```

## Operator-memory corrections

- Prior digests (2026-09-22) left the architectures.py enumeration
  expansion as a Tier-2 "pending operator call" item; 2026-10-16
  downgraded + shipped the October drift the same way; this run
  does the same for the November drift (flux2dev / flux3klein /
  krea2 / qwen_image / minimax_h3 / skyreels / longcat / aurasr).
  No standing decision has been broken — the expansion is
  docstring-only, as before.
- `.githooks/leak-patterns` exclusion-list follow-up (filed by
  2026-09-22, closed by 2026-10-16) stays closed — nothing in this
  diff reopens it.

## Follow-ups to consider for the next cycle

- `DEEP_DIVE.md` "All 75 Tools" sum-check: section subtotals add to
  **68** (Generate 7 + Klein 9 + Enhance 9 + Face 7 + Style 4 +
  Select 3 + Video 7 + Studios 7 + Quick 7 + Tools 8), but every
  header, anchor, badge and the hero tagline still say **75**. The
  parenthetical mid-section joke says "we will not be adding a 70th
  (officially)", which hints the author treats this as hyperbolic
  rather than literal. Not safe to auto-fix from source alone —
  needs an operator call on whether the canonical number is 68, 75,
  "near 70", or should be regenerated from the live GIMP menu. Parked
  as a T2 candidate for the next cycle rather than shipped here.
- Trending LLM `thinkingmachines/Inkling-2-Mini` (image-text-to-text,
  ~4M downloads of the Unsloth GGUF in ~1 week) — not relevant to
  the image/video stacks but worth noting as a candidate for the
  local-LLM prompt-enhancement slot if the operator ever wants to
  move off the LM Studio default.
