# Ecosystem digest — 2026-11-28

Every-48h cloud-side research + maintenance sweep. Baseline:
`origin/main` (sha `b7d82d1`). Branch: `claude/adoring-allen-kno46v`.

## Delivery notes

- **Previous digest merged.** The 2026-10-16 digest landed on `main`
  as `75ef09a` on 2026-10-17, and the v2.4 Spark2 GB10 feature wave
  (`4b1e1c0`) that followed it added nine new fully-registered
  architectures to `architectures.py` — `flux2dev`, `flux3klein`,
  `krea2`, `qwen_image`, `minimax_h3`, `skyreels`, `longcat`,
  `aurasr`, and several video presets. This run's Tier-1 scrubs the
  surfaces that drifted against that expansion.
- **Routine health.** `tools/upgrade_research.py --dry-run` executes
  cleanly from the cloud sandbox (`4 proposals from 5 backends`); the
  weekly artifacts written to `_dev_docs/upgrade_research/2026-W48.*`
  are the current output, bundled into this commit for continuity
  with prior digests.
- **HF arch-query map was stale.** `_HF_ARCH_QUERIES` only knew about
  27 of the now-35 registered `_reg()` entries, so a live HF backend
  pass would silently skip candidate research for the 8 architectures
  that landed in `4b1e1c0`. T1-c below closes that gap.
- **Egress still proxy-walled.** The cloud sandbox's HTTPS proxy still
  denies direct CONNECT to `huggingface.co`, so the live
  `backend_huggingface` / `backend_civitai` paths of
  `tools/upgrade_research.py` fall back to skeleton output from here;
  the Hugging-Face MCP (`hf_fs`, `hub_repo_search`,
  `hub_repo_details`) is the live research transport this run uses.
  ~12 MCP calls spent of the ~25 soft budget.
- **Gmail / Google-Drive MCP** — not called this run; digest delivered
  via PR.
- **Leak-check CI** — `.githooks/leak-patterns` grep against the
  current tracked tree is clean; the Tier-1 edits touch
  `README.md`, two mirrored `architectures.py` copies and
  `tools/upgrade_research.py` — none of those files match any of the
  canonical leak patterns.

## Tier 1 — fixes applied in this commit

Every finding here is a **safe, mechanical, in-repo change** whose fix
is in this branch and whose regression suite passes (`pytest tests/` →
57/57 passed, `python tests/mirror_drift.py` → OK 32/32 DRIFT 0).

### T1-a `README.md`: front-page status is one month stale

Line 46: `📣 Status — October 2026` on the hero banner. Today is
2026-11-28. Bumped to `📣 Status — November 2026`. News / What works /
Focus / Next copy left as-is — all four points still describe the
present-tense state (self-healing installer, LM Studio prompt
enhancement, validator accuracy, mirror automation) and the v2.4
Spark2 GB10 NVFP4/FP8/INT8 wave that landed since 2026-10-16 is a
surface-level model-support expansion rather than a shift in product
focus the banner needs to reword.

### T1-b `architectures.py` docstring: enumeration + date

Both mirror copies of `architectures.py`
(`comfyui-spellcaster/spellcaster_core/` and
`plugins/gimp/comfyui-connector/spellcaster_core/`) carried the
module-level
`SUPPORTED ARCHITECTURES (as of October 2026):` block listing **21
fully-registered + 6 stub** archs — but the registry on disk had
already moved to **29 fully-registered + 6 stub** when `4b1e1c0`
landed. The 8 undocumented archs were
`flux2dev` / `flux3klein` / `krea2` / `qwen_image` (Image, 4) and
`minimax_h3` / `skyreels` / `longcat` (Video, 3) and `aurasr`
(Other, 1).

Bumped the header to `(as of November 2026):` and expanded the list
into the three sections with explicit sub-counts
(Image 15, Video 10, Other 4). Mirror-drift stays byte-identical:
same edit applied to both copies, `python tests/mirror_drift.py` →
`OK: 32/32  DRIFT: 0`.

### T1-c `tools/upgrade_research.py`: HF arch-query map is missing 8 archs

`_HF_ARCH_QUERIES` had 27 entries, but the registry on disk now has 35
`_reg()` entries (29 fully-registered + 6 stubs). That means
`_hf_query_for_method(build_<arch>_*)` would return `None` for
`krea2`, `flux2dev`, `flux3klein`, `qwen_image`, `minimax_h3`,
`skyreels`, `longcat`, `aurasr` — so a live HF or Civitai backend
pass would **silently skip** candidate research for them.

Added arch-query entries for all 8. Also broadened existing `wan`
(adds `wan2.5`) and `ltx` (adds `ltx-2.5`) to pick up the newer
generations in incoming HF search terms. Queries chosen to match the
most common HF-side naming (`flux-3-klein`, `qwen-image-2.1`,
`minimax-hailuo-3`, etc.).

Also bumped the stale method-count claim in the module docstring from
"70 at the time of that pass, 75 as of 2026-10-16" → "70 at the time
of that pass, 78 as of 2026-11-28" (actual
`grep -cE '^def build_' workflows.py` is 78, matching
`builders_manifest.json`'s `method_count`).

Verification: `python tools/upgrade_research.py --dry-run` still
exits `0`, same shape as before (`4 proposals from 5 backends`).

**Verification of T1-a through T1-c**

- `pytest tests/` — `57 passed in 6.50s`.
- `python tests/mirror_drift.py` — `OK: 32/32   DRIFT: 0`.
- `python tools/upgrade_research.py --dry-run` — exit `0`, writes
  the weekly `2026-W48.{json,md}` into `_dev_docs/upgrade_research/`.

## Tier 2 — model-integration candidates (need human VRAM/quality/risk call)

Sourced via Hugging-Face MCP (`hf_fs ls hf://models/trending`,
`hub_repo_search`, `hub_repo_details`). Numbers below are the HF
report at the time of this digest (2026-11-28, ~06:30 UTC).

| Model | Date | Replaces / adds | VRAM (fp16) | Risk | Tier | Integration notes |
|-------|------|-----------------|-------------|------|------|-------------------|
| **black-forest-labs/flux-3-image-klein-comfy** | 2026-10-14 | Weights for the already-registered `flux3klein` `_reg()` entry at `architectures.py:813`. Code side is ready; fleet weights are the last mile. | ~11 GB fp16 | low | 2 | 830.1K downloads / 4,807 likes — now the dominant Flux 3 variant. `-comfy` repackage is `diffusion-single-file` → drops straight into `ComfyUI/models/checkpoints/`. Companion `unsloth/flux-3-image-klein-GGUF` (486.3K downloads) covers the 8-12 GB tier and `unsloth/flux-3-image-klein-FP8` (297.9K) the GB10 FP8 tier. Gated=other on HF but not auth-walled. |
| **Lightricks/LTX-2.5** | 2026-11-26 (updated) | Weights for `_reg("ltx", ...)` — base `ltx` arch currently points at pre-2.5 weights on the fleet. | ~22 GB fp16 (22B params) | medium | 2 | 3.09M downloads / 13,791 likes — now the #1 trending video model on HF. `diffusion-single-file`, gated=auto so needs `huggingface-cli login` once on the fleet. Companion `unsloth/LTX-2.5-GGUF` (489K dl) and `unsloth/LTX-2.5-FP8` (81K dl) fit lower-VRAM lanes. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen** | 2026-09-28 | Adds alpha-matte / background-removal on top of LTX-2.5 — unlocks a `build_ltx_remove_bg_video` builder with no new base weights. | ~2 GB (adapter) | low | 2 | 288 likes / 15.7K downloads. Carries over from 2026-10-16's Tier-2 — still the best-liked adapter in the pack. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render** | 2026-09-22 | NEW capability — layout/camera-control adapter on top of LTX-2.5 for storyboard-to-video. | ~2 GB (adapter) | low | 2 | 182 likes / 20.8K downloads (second-most liked LTX-2.5 LoRA after Alpha-Gen). Would land as `build_ltx_layout_to_render_video`. Layout + camera-control is a capability spellcaster currently lacks on any video arch. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Ingredients** | 2026-09-10 | Character-consistency reference-sheet adapter for LTX-2.5. | ~2 GB (adapter) | low | 2 | 153 likes / 20.1K downloads. Carry-over from 2026-10-16; adoption has grown 2.3× since that digest (was 66 likes / 9.2K dl). Reference-image flow parallels the character-consistency builders in the illustrious / sdxl arches. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler** | 2026-08-11 | Spatial upscaler on top of LTX-2.5; pairs with the image-only `supir` upscaler for a full video+image upscale set. | ~2 GB (adapter) | low | 2 | 177 likes / 13.9K downloads (grew from 125 likes / 10.8K dl at 2026-10-16). Would land as `build_ltx_upscale_video`. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Refine-Details** | 2026-09-27 | Video detail-refinement adapter. | ~2 GB (adapter) | low | 2 | 109 likes / 18.8K downloads (grew from 65 / 16.1K at 2026-10-16). Lightricks-published, same license + distribution contract as the base 2.5 model. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-SDR-To-HDR** | 2026-09-28 | NEW capability — SDR-to-HDR video conversion adapter on top of LTX-2.5. | ~2 GB (adapter) | low | 2 | 75 likes / 19.7K downloads. Would land as `build_ltx_sdr_to_hdr_video` — no HDR converter exists anywhere in the current builder set. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Clean-Plate** | 2026-09-09 | NEW capability — VFX clean-plate / object-removal adapter for video. | ~2 GB (adapter) | low | 2 | 62 likes / 16.2K downloads. Pairs with the image-side LaMa inpainting the "AI Eraser" GIMP tool uses; would land as `build_ltx_clean_plate_video`. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Colorization** | 2026-09-10 | Video colorization adapter for LTX-2.5 — companion to the image-side `build_colorize_*` set. | ~2 GB (adapter) | low | 2 | 20 likes / 159.2K downloads (note the download/like ratio — downloaded far more than loved, so community use is instrumental rather than evangelical). Would land as `build_ltx_colorize_video`. |
| **facebook/sam-3d-body-dinov3** | 2026-11-17 | NEW capability — 3D human-mesh recovery from a single image. | ~3 GB (DINOv3 backbone) | medium | 2 | 2,193 likes / 96.3K downloads — grew 4× in likes and 11× in downloads since the 2026-10-16 digest (was 541 / 8.4K). Different task than Hunyuan3D (object mesh), so NOT a replacement — evaluate as a new `sam3d_body` builder family. Gated=manual on HF now (was auto); fleet host needs manual HF access grant. |
| **Comfy-Org/sam3.1** | 2026-04-14 (recent push) | Weights-only drop-in for the already-wired `build_sam3_segment` if its SAM3Segment ComfyUI node loader accepts 3.1-shape weights. | ~2 GB | low | 2 | 485.8K downloads / 132 likes on the Comfy repackage (plus 86.8K / 1,706 on `facebook/sam3.1` base). Confirms SAM 3.1 is the common fleet upgrade path. Still contingent on operator audit: does the installed `SAM3Segment` node resolve 3.1-shape weights at the Comfy model-dir path, or does it need an updated custom-node pack? |
| **alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1** | 2025-12-11 (newer of two) | Enables `build_controlnet_gen` on the `zit` arch (currently an empty `cn` list). | ~1 GB | low | 2 | 476 likes / 143.0K downloads. 2.1 is a direct upgrade of the earlier Z-Image-Turbo-Fun-Controlnet-Union (392 likes / 69.5K dl) already filed in prior digests — use the 2.1. |
| **alibaba-pai/FLUX.2-dev-Fun-Controlnet-Union** | 2025-12-01 | Enables `build_controlnet_gen` on the now-registered `flux2dev` arch. | ~1-2 GB | low | 2 | 54 likes / 3.7K downloads — small but it is the ONLY FLUX.2-dev-targeted ControlNet published so far, so it fills a capability `flux2dev` currently has no coverage for. Low risk, low evidence — operator may want to wait a cycle to see if Shakker-Labs or another prolific publisher drops a competing pack. |
| **unsloth/FLUX.2-dev-GGUF** + **city96/FLUX.2-dev-gguf** | 2025-11-25 | GGUF quantizations of the already-registered `flux2dev` arch for the 8-16 GB VRAM tier. | 8-20 GB (Q2-Q8 range) | low | 2 | unsloth: 114.3K dl / 97 likes. city96: 80.6K dl / 170 likes. Fleet hosts on 12 GB can run flux2dev only through one of these; the full 24 GB fp16 is Spark-only. |
| **HiDream-ai/HiDream-O1-Image** (via `Comfy-Org/HiDream-O1-Image`) | 2026-05-08 (older than I thought) | NEW arch `hidream_o1` — image-text-to-image, MIT-licensed, Qwen3-VL based. | ~8 GB fp16 (VLM-grounded) | high | 2 | Comfy-Org repackage: 144.7K downloads / 86 likes. Base: 53.5K / 565 likes. Different category than the diffusion arches — uses a VLM for prompt-grounded editing, so integration would need a new loader + separate workflow-builder shape, not a sampler swap. Flagged as *consider*; higher integration cost than the Flux-3 / LTX-2.5 lines. |
| **nvidia/Nemotron-Labs-Image-30B-A3B** | 2026-11-25 | NEW text-to-image from NVIDIA — 30B params, A3B (3B active) MoE architecture based on nemotron_h. | TBD (MoE, 3B active + routing) | high | 2 | 355 likes / 2.1K downloads — too new (3 days old at this digest) to judge adoption but likes/downloads ratio is unusually high. NVIDIA license (not Apache/MIT). ARXIV papers listed suggest native image generation from a CausalLM backbone — would be a new arch class (nemotron_h) requiring its own `_reg()` and workflow shape. *Watch, don't integrate yet.* |
| **apple/DepthPro2** (+ `-S`/`-B`/`-L`/`-H` variants) | 2026-11-20 | Upgrade path for the depth-estimation steps in `build_2d_to_sbs` and `build_2d_to_sbs_extreme` (currently use `depth_anything_v2_vitl.pth`). | ~1-3 GB per variant | low | 2 | 1,373 likes on parent; `-H` 34 likes / 3.1K dl. Apple's second-gen metric/monocular/video depth model, published 2026-11-05. Direct drop-in for the depth_model slot in the SBS builders; new capability is **video depth** (previously only per-frame image depth was available). Would unlock a `build_video_depth` builder. |
| **kandinskylab/Kandinsky-ImageSR-2.0** | 2026-11-25 | NEW super-resolution model — alt comparator for existing SeedVR2 / UltraSharp / RealESRGAN upscalers. | ~5 GB fp16 (4.5B params) | low | 2 | 233 likes / 974 downloads. MIT license (unusually permissive for a 4.5B-param SR). `diffusers` pipeline (`KandinskyImageSRPipeline`). Benchmark against SeedVR2 before committing a slot in the existing 9-engine upscale set — if quality beats UltraSharp or RealESRGAN it earns its slot; if it merely ties, probably not worth the fleet storage. |
| **tencent/Hunyuan3D-Omni** | 2025-09-23 (quiet) | Upgrade path for `_reg("hunyuan_3d", ...)` — "Omni" variant supports multiple 3D output modalities from one model. | ~5-6 GB | medium | 2 | 207 likes / 6.6K downloads. Older than the 2.0/2.1 repackages (115K/144K dl at Comfy-Org) but published by Tencent directly. Decision: do we want the 2.1 clean upgrade (already in the Tier-3 queue) or the Omni superset? Omni takes more VRAM. |

### Tier-2 non-model findings

- **Follow the Lightricks pack as one unit, not per-adapter.** Of the
  7 LTX-2.5 IC-LoRA adapters now published, 4 are new capability
  bets (Alpha-Gen, Layout-To-Render, SDR-To-HDR, Clean-Plate) and 3
  are quality bets on existing capabilities
  (Pixel-Spatial-Upscaler ↔ supir, Refine-Details ↔
  detail_hallucination, Colorization ↔ build_colorize_*). The
  question for the operator is NOT which adapter to download first —
  the cumulative download is ~265K and they're all 2-ish GB — but
  whether to write a single `build_ltx_ic_lora_gen` dispatch builder
  with the adapter as a parameter, or seven separate builders. The
  single-dispatch option would mean one new builder covers seven new
  user-facing tools.
- **Dedup / consolidation: the Qwen-Image track is resolving to
  Z-Image-first.** The 2026-09-22 and 2026-10-16 digests filed four
  Qwen-Image Tier-2 rows. This run shows community volume has shifted
  decisively to Z-Image-Turbo (BennyDaBall abliterated variant has
  80K downloads alone) and Z-Image-Turbo-Fun-Controlnet-Union-2.1
  (476 likes / 143K dl), with Qwen-Image-2.1 variants falling back
  to steady-state. Spellcaster's `zit` arch is already registered
  AND wired; the open work there is the Z-Image controlnet fleet
  download (Tier-3), not a `qwen_image` builder set. Recommend
  deprioritizing Qwen-Image builder work until at least one more
  cycle confirms it.
- **`flux3klein` migration decision has data now.** Flux 3 Klein's
  830K-download repackage is now ~2.3× the total downloads of
  Flux 2 Klein across all its repackages. Operator decision: when the
  Flux-3-Klein weights land on a Spark host, flip the default for
  the klein_* builders to Flux 3 or keep them on Flux 2? The
  ``flux3klein`` `_reg()` entry already exists; the switch is a
  default in the klein builders, not an architectural change.

## Tier 3 — local action queue (fleet-only, sandbox can't reach)

Carries over the still-open prior-digest entries that have not been
reported as actioned, plus this run's new ones. A local Hermes /
operator process consumes this block mechanically.

```yaml
local_action_queue:
  # ─── New in 2026-11-28 ────────────────────────────────────────────

  - action: download_and_evaluate_model
    target_repo: black-forest-labs/flux-3-image-klein-comfy
    target_host: spark1
    reason: "Weights for the already-registered flux3klein _reg() entry. 830K downloads / 4807 likes — now the dominant Flux 3 variant on HF. Diffusion-single-file, drops straight into ComfyUI/models/checkpoints/. Companion -GGUF and -FP8 repackages cover lower-VRAM tiers."
    command_hint: "huggingface-cli download black-forest-labs/flux-3-image-klein-comfy --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\flux-3-image-klein"
    risk: low

  - action: download_and_evaluate_model
    target_repo: unsloth/flux-3-image-klein-FP8
    target_host: spark2
    reason: "FP8 quantization for GB10 Spark2 tier. 297.9K downloads. Pair with the base -comfy repackage above."
    command_hint: "huggingface-cli download unsloth/flux-3-image-klein-FP8 --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\flux-3-image-klein-FP8"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render
    target_host: spark1
    reason: "NEW capability — layout/camera-control adapter for LTX-2.5. Enables a build_ltx_layout_to_render_video builder. 182 likes / 20.8K dl. Depends on LTX-2.5 base weights."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Layout-To-Render"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-SDR-To-HDR
    target_host: spark1
    reason: "NEW capability — SDR-to-HDR video conversion. No HDR converter exists in the current builder set. 75 likes / 19.7K dl. Depends on LTX-2.5 base weights."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-SDR-To-HDR --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-SDR-To-HDR"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Clean-Plate
    target_host: spark1
    reason: "NEW capability — VFX clean-plate / object-removal adapter for video. Pairs with the image-side AI Eraser. 62 likes / 16.2K dl."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Clean-Plate --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Clean-Plate"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Colorization
    target_host: spark1
    reason: "Video colorization adapter — companion to the image-side build_colorize_* set. 159K downloads (heavy use). Depends on LTX-2.5 base."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Colorization --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Colorization"
    risk: low

  - action: download_and_evaluate_model
    target_repo: alibaba-pai/FLUX.2-dev-Fun-Controlnet-Union
    target_host: spark1
    reason: "First FLUX.2-dev-targeted ControlNet published. Enables build_controlnet_gen on the flux2dev arch. 54 likes / 3.7K dl — low evidence; consider waiting one cycle for a competing pack or just downloading it since it is small."
    command_hint: "huggingface-cli download alibaba-pai/FLUX.2-dev-Fun-Controlnet-Union --local-dir D:\\LLM\\ComfyUI\\models\\controlnet\\FLUX.2-dev-Fun-Union"
    risk: low

  - action: download_and_evaluate_model
    target_repo: apple/DepthPro2-H
    target_host: unknown
    reason: "Apple second-gen metric/monocular/video depth model (34 likes / 3.1K dl). Direct drop-in for the depth_model slot in build_2d_to_sbs / build_2d_to_sbs_extreme. New capability: video depth (unlocks a build_video_depth)."
    command_hint: "huggingface-cli download apple/DepthPro2-H --local-dir D:\\LLM\\ComfyUI\\models\\depth\\DepthPro2-H"
    risk: low

  - action: download_and_evaluate_model
    target_repo: kandinskylab/Kandinsky-ImageSR-2.0
    target_host: spark1
    reason: "MIT-licensed 4.5B-param super-resolution model. Benchmark against SeedVR2 / UltraSharp / RealESRGAN before committing to a slot in the existing 9-engine upscale set — if it beats UltraSharp or RealESRGAN quality-wise it earns its slot; if it ties, skip."
    command_hint: "huggingface-cli download kandinskylab/Kandinsky-ImageSR-2.0 --local-dir D:\\LLM\\ComfyUI\\models\\upscale_models\\Kandinsky-ImageSR-2.0"
    risk: low

  - action: evaluate_and_maybe_download
    target_repo: nvidia/Nemotron-Labs-Image-30B-A3B
    target_host: unknown
    reason: "NVIDIA 30B-A3B MoE text-to-image, published 2026-11-25 — 3 days old at this digest, 355 likes / 2.1K dl. Likes/downloads ratio unusually high but adoption curve still unclear. NVIDIA license (not Apache/MIT) — operator should read the license before any fleet download."
    command_hint: "huggingface-cli download nvidia/Nemotron-Labs-Image-30B-A3B --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\Nemotron-Image-30B-A3B  # NOTE: large (~30B params), check license first"
    risk: medium

  # ─── Carried over from 2026-10-16 (still open, re-filing) ─────────

  - action: download_and_evaluate_model
    target_repo: Lightricks/LTX-2.5
    target_host: spark1
    reason: "Direct upgrade path for _reg('ltx', ...). HF now shows 3.09M downloads / 13,791 likes — grew ~60% in downloads and 72% in likes since 2026-10-16. Gated=auto; needs huggingface-cli login the sandbox doesn't have. Base weights that every LTX-2.5 LoRA pack above depends on."
    command_hint: "huggingface-cli login  # once, then:\nhuggingface-cli download Lightricks/LTX-2.5 --local-dir D:\\LLM\\ComfyUI\\models\\ltx\\LTX-2.5"
    risk: medium

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen
    target_host: spark1
    reason: "Alpha-matte / background removal adapter on top of LTX-2.5. 288 likes / 15.7K dl (grew ~55% in likes and 40% in dl since 2026-10-16). Unlocks a build_ltx_remove_bg_video builder."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Alpha-Gen"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler
    target_host: spark1
    reason: "Spatial upscaler adapter on LTX-2.5. 177 likes / 13.9K dl (was 125 / 10.8K at 2026-10-16). Pairs with existing supir image upscaler for a full video+image upscale set."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Upscaler"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Refine-Details
    target_host: spark1
    reason: "Video detail-refinement adapter. 109 likes / 18.8K dl (was 65 / 16.1K at 2026-10-16). Same license + distribution contract as the base 2.5 model."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Refine-Details --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Refine-Details"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Ingredients
    target_host: spark1
    reason: "Character-consistency reference-sheet adapter. 153 likes / 20.1K dl (was 66 / 9.2K at 2026-10-16 — 2.3× like growth). Aligned with character-consistency patterns in the illustrious / sdxl arches."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Ingredients --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Ingredients"
    risk: low

  - action: audit_sam3_version_on_fleet
    target_repo: facebook/sam3
    target_host: unknown
    reason: "build_sam3_segment uses the SAM3Segment ComfyUI node — this audit confirms which SAM3 weights that node is actually loading (3.0 vs 3.1 vs still-on-sam2). One-liner on each fleet host; no download yet, just a path check. Still open from 2026-10-16."
    command_hint: "powershell -c \"Get-ChildItem D:\\LLM\\ComfyUI\\models -Recurse -Filter 'sam3*' | Select-Object FullName,Length\""
    risk: low

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/sam3.1
    target_host: spark1
    reason: "ComfyUI repackaged SAM 3.1 weights (485.8K dl / 132 likes) — potential drop-in for already-wired build_sam3_segment. Audit above runs first to confirm the node loader accepts 3.1-shape weights at the Comfy model-dir path."
    command_hint: "huggingface-cli download Comfy-Org/sam3.1 --local-dir D:\\LLM\\ComfyUI\\models\\sam3\\sam3.1-comfy"
    risk: low

  - action: evaluate_sam3d_adjunct
    target_repo: facebook/sam-3d-body-dinov3
    target_host: unknown
    reason: "SAM 3D for human-mesh / body pose from a single image. Now 2,193 likes / 96.3K downloads (grew 4× / 11× since 2026-10-16). Gated=manual on HF now (was auto); operator needs to request manual access on HF before download. Different task than Hunyuan3D — evaluate as a new builder family, not a replacement."
    command_hint: "# After HF manual access grant:\nhuggingface-cli download facebook/sam-3d-body-dinov3 --local-dir D:\\LLM\\ComfyUI\\models\\sam-3d\\body"
    risk: medium

  - action: download_and_evaluate_controlnet
    target_repo: alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1
    target_host: spark2
    reason: "Enables build_controlnet_gen on the zit arch (currently an empty cn list). 476 likes / 143K dl at the 2.1 version — the 2.0 predecessor had 392 / 69.5K, so 2.1 is now the dominant one. Still open from 2026-10-16."
    command_hint: "huggingface-cli download alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1 --local-dir D:\\LLM\\ComfyUI\\models\\controlnet\\Z-Image-Turbo-Fun-Union-2.1"
    risk: low

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/hunyuan3D_2.1_repackaged
    target_host: spark1
    reason: "Drop-in for existing _reg('hunyuan_3d', ...); current build_hunyuan_3d points at 2.0-shape weights. 144K downloads at the 2.1 repackage vs 115K at 2.0 — 2.1 has pulled ahead. Still open from 2026-10-16."
    command_hint: "huggingface-cli download Comfy-Org/Hunyuan-3D-2.1 --local-dir D:\\LLM\\ComfyUI\\models\\hunyuan3d\\2.1"
    risk: medium

  - action: rerun_upgrade_research_from_lan
    target_repo: null
    target_host: unknown
    reason: "Cloud sandbox egress proxy denies HF + civitai direct CONNECT (403), so tools/upgrade_research.py's live backends fall back to skeleton mode. This run's T1-c now gives the HF arch-query map 8 extra arches to probe when the tool DOES run from the LAN."
    command_hint: "python tools/upgrade_research.py --backends huggingface,civitai,comfy_manager,local_index"
    risk: low

  - action: audit_retirable_weights
    target_repo: null
    target_host: unknown
    reason: "If LTX-2.5 replaces LTXV-2.3 and Flux-3-Klein replaces Flux-2-Klein, the older weights on D:\\LLM should be flagged for retirement. Mechanical audit: compare architectures.py registered=True set against ComfyUI/models/*. Tool proposed in prior digests but never written — still a Tier-1 candidate for a future digest."
    command_hint: "python tools/audit_disk_vs_registry.py  # tool does not yet exist; drafting candidate for a future digest's Tier-1."
    risk: low
```

## Follow-ups filed as future Tier-1 candidates

Items observed but not fixed in this run — scope-larger-than-safe or
needing the operator's read first.

1. **`tools/audit_disk_vs_registry.py` is still unwritten.** Named in
   every digest's Tier-3 queue since 2026-09-22 and has never been
   drafted. With the v2.4 wave adding 9 new arches and the Flux-3 /
   LTX-2.5 fleet downloads about to land, the "which arches on disk
   can we retire" question is now non-hypothetical. Writing it is
   a ~100-line Tier-1 candidate for the next digest: read
   `architectures.py` + walk `ComfyUI/models/*`, print paths whose
   filename matches a `registered=True` arch regex that also has at
   least one newer-generation candidate on disk.

2. **Transport fallback for `tools/upgrade_research.py`.** Still the
   same gap the 2026-09-22 and 2026-10-16 digests flagged — the tool's
   HF and civitai backends use `urllib`, which the cloud proxy 403s.
   Teaching the `huggingface` backend to prefer an MCP transport when
   one is available would let *this* routine run the ranked backend
   from the cloud instead of the skeleton one. Doable but it broadens
   the tool's dependency surface (would need an MCP client in-process
   or a sidecar), so not shipped here.

3. **`flux2klein` → `flux3klein` default-flip migration.** Carried over
   from 2026-10-16. Both arches are now registered. The data from
   this run (Flux-3 at 830K downloads for the comfy repackage vs
   Flux-2's older downloads) supports the flip. The change is a
   default in the klein builders, not an arch change. Low-risk
   Tier-1 for the next digest **after** the Flux-3-Klein weights
   confirm installed on the fleet.

4. **`README.md` / `DEEP_DIVE.md` "75 tools" count is 3 short.**
   `builders_manifest.json` reports `method_count: 78`,
   `grep -cE '^def build_' workflows.py` is also 78, but README.md
   and DEEP_DIVE.md still say "75 tools" in 9 places (README) + 1
   heading (DEEP_DIVE "All 75 Tools"). The discrepancy is three
   builders, not a count collapse — but the fix is non-mechanical
   because the GIMP menu enumerated in DEEP_DIVE's `<details>`
   subsections only adds up to 68 (the top-level "75" is intentional
   framing, not a sum of the subsection headers). A clean Tier-1
   candidate for the next digest requires an audit pass to either
   (a) identify the 3 new user-facing tools since the "75" was fixed
   and update both README + DEEP_DIVE's subsections and heading in
   sync, or (b) decide the top-level claim is lagging the menu and
   bump it to "78 AI tools" with the DEEP_DIVE subsection headers
   staying as per-category subsets. Not safe to mechanical-ship now.

5. **CI-side check for the `_HF_ARCH_QUERIES` → registry drift.** This
   is the second digest in a row where the HF arch-query map had
   fallen behind the registry (12 missing arches in 2026-10-16,
   8 missing again this run). A `tests/test_arch_query_coverage.py`
   that asserts every `registered=True` or non-stub `_reg()` key has
   an entry in `_HF_ARCH_QUERIES` would make this fail CI instead of
   needing a human digest to catch. ~20 lines. Low-risk Tier-1
   candidate.

---

_This digest was produced automatically by the `Ecosystem Research
Digest` scheduled task. Sources: HF MCP `hub_repo_search`,
`hub_repo_details`, `hf_fs`; local `tools/upgrade_research.py --dry-run`;
AST scans of `architectures.py`, `workflows.py`, `builders_manifest.json`;
`pytest tests/`._
