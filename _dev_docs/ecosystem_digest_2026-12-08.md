# Ecosystem digest — 2026-12-08

Every-48h cloud-side research + maintenance sweep. Baseline:
`origin/main` (sha `b7d82d1`). Branch: `claude/adoring-allen-vkqzi0`.

## Delivery notes

- **Previous digest status.** The 2026-10-16 digest landed as `75ef09a`
  on `main`; since then 14 more commits have shipped on `main` (new
  arches `flux2dev`, `flux3klein`, `krea2`, `qwen_image`, `minimax_h3`,
  `skyreels`, `longcat`, `aurasr`; Spark2 GB10 NVFP4/FP8/INT8 support
  via `4b1e1c0`; ground-truth LLM context manifest via `ecf4249`; a few
  LoRA-metadata / license audits by Hermes). This run starts on current
  `main`.
- **Routine health.** `tools/upgrade_research.py` is present and
  `--dry-run` executes cleanly (`4 proposals from 5 backends`). No
  skeleton draft needed this run.
- **Egress still proxy-walled.** Same as 2026-09-22 / 2026-10-16: the
  cloud sandbox's HTTPS proxy denies direct CONNECT to
  `huggingface.co` / `civitai.com`, so the live `backend_huggingface`
  / `backend_civitai` paths of `tools/upgrade_research.py` return
  nothing from here; Hugging-Face MCP (`hf_fs ls`, `hf_fs search`,
  `hub_repo_details`) is the live path from the cloud this run uses.
  ~10 MCP calls spent of the ~25 soft budget.
- **Gmail / Google-Drive MCP** — not called this run; the digest is
  delivered as the PR itself.
- **Leak-check CI** — scanned current `main`'s tracked tree with the
  canonical pattern list from `.githooks/leak-patterns` under the same
  file-exclusion set the CI workflow uses; **clean**
  (`git grep` exit `1` i.e. no match, the pass case). No regression
  from this branch's diff.

## Tier 1 — fixes applied in this commit

Every finding here is a **safe, mechanical, in-repo change** whose fix
is in this branch and whose regression suite passes
(`pytest tests/` → 57/57, `tests/mirror_drift.py` → OK 32/32,
`tools/build_builders_manifest.py` → 78 methods).

### T1-a `README.md`: front-page status is two months stale

`📣 Status — October 2026` on the hero banner. Today is 2026-12-08.
Bumped to `📣 Status — December 2026`. News/Focus/Next copy left
as-is — the described items (installer self-healing, LM Studio prompt
enhancement, mirror sync, Spark2 GB10 NVFP4/FP8/INT8 shipping) are all
past-tense "landed" wording that still reads correctly today.

The `75 AI tools` subtitle on the same hero banner is *also* stale
(manifest is now 78), but that one is **not** a safe mechanical fix:
`DEEP_DIVE.md` has a per-section tool-count breakdown
(`Generate (7)`, `Flux 2 Klein (9)`, `Enhance (9)`…) whose sum is `75`
and whose anchor is `#all-75-tools`. Bumping just the README number
would create a drift against DEEP_DIVE's per-section layout, and
bumping DEEP_DIVE itself needs the actual *names* of the three new
public tools (not just the three new builders — some new builders may
not be user-facing tools). Downgraded to Tier-2 follow-up (see
below).

### T1-b `architectures.py` docstring: enumeration + date, both copies

Both copies of `architectures.py`
(`comfyui-spellcaster/spellcaster_core/` and
`plugins/gimp/comfyui-connector/spellcaster_core/`) carried the
module-level `SUPPORTED ARCHITECTURES (as of October 2026):` header,
listing 21 fully-registered + 6 stubs — the shape as of the last
digest. The registry has moved on:

- **35 `_reg()` entries total** (up from 27).
- **28 fully-registered** (up from 21). New: `flux2dev`, `flux3klein`,
  `krea2`, `qwen_image` on the image side; `minimax_h3`, `skyreels`,
  `longcat` on the video side; `aurasr` under Other.
- **7 stubs** (up from 6). Notable: `flux_kontext` is **actually
  `registered=False`** in the source
  (`architectures.py:956`), but the prior docstring listed it under
  "Image fully-registered" — a docstring-vs-source drift this run
  resolves.

Bumped the date header to `(as of December 2026):` and expanded the
enumeration to match the on-disk registry exactly, with the three
sections (Image 15, Video 10, Other 4) and `flux_kontext` moved to
the stubs block. Identical edit applied to both copies;
`python tests/mirror_drift.py` → `OK: 32/32  DRIFT: 0`.

Rationale for shipping this as Tier-1 (same as 2026-10-16's T1-b):
the registry itself remains source-of-truth; the docstring is
docstring-only; `registered=` is explicit on each `_reg()` call so
there is no judgement in which section each arch goes.

### T1-c `tools/upgrade_research.py`: HF arch-query map + stale method count

Two mechanical fixes to the research tool, same bug class as
2026-10-16's T1-c:

1. `_HF_ARCH_QUERIES` had 26 entries but the registry has 35 — so
   `_hf_query_for_method(build_<arch>_*)` returned `None` for the 8
   arches added since October (`flux2dev`, `flux3klein`, `krea2`,
   `qwen_image`, `minimax_h3`, `skyreels`, `longcat`, `aurasr`). A
   live `huggingface` or `civitai` backend run would silently skip
   candidate research for them. Added mappings for each, using the
   HF-side naming conventions I just confirmed exist via MCP search
   (e.g. `"flux3klein": [..., "flux-3-image-klein"]` matches the
   857K-download `black-forest-labs/flux-3-image-klein-comfy` repo).
2. Module docstring said `75 as of 2026-10-16`; current manifest is
   **78 as of 2026-12-08**. Bumped.

Verification: `python tools/upgrade_research.py --dry-run` still
exits `0`, same `4 proposals from 5 backends` output; `pytest tests/`
→ `57 passed`.

**Verification of T1-a through T1-c**

- `pytest tests/` — `57 passed in 7.88s`.
- `python tools/upgrade_research.py --dry-run` — exit `0`, same
  shape as before the arch-query map expansion.
- `python tests/mirror_drift.py` — `OK: 32/32   DRIFT: 0`.
- `python tests/night_maintenance.py --dry-mode --quiet` — exit `0`.
- `python tools/build_builders_manifest.py` — `wrote … (78 methods)`;
  no manifest regen required (file on disk already matches).
- Leak-check: `git grep -nIEi "$patterns" -- <CI-exclusions>` exit
  `1` (no match, i.e. pass case).

## Tier 2 — model-integration candidates (need human VRAM/quality/risk call)

Sourced via Hugging-Face MCP (`hf_fs ls hf://models/trending`,
`hf_fs search`, `hub_repo_details`). Numbers below are the HF report
at the time of this digest (2026-12-08).

| Model | Date | Replaces / adds | VRAM (fp16) | Risk | Tier | Integration notes |
|-------|------|-----------------|-------------|------|------|-------------------|
| **unsloth/Qwen-Image-2.1-Turbo-GGUF** | 2026-11-11 | GGUF Q4/Q6/Q8 path for the already-registered `qwen_image` arch | ~6 GB (Q4_K_M), ~9 GB (Q6_K), ~12 GB (Q8_0) | low | 2 | **2.43M downloads / 124 likes.** The GGUF variant has eclipsed the base Qwen-Image-2.1 repo (~17K downloads) as the de-facto community path. `qwen_image` already landed via `_reg("qwen_image", ...)` at `architectures.py:911`; this is a weights-path decision for the 12 GB tier. No new builder work needed. |
| **abenzerps/Qwen-Image-2.1-Turbo-Quantized** | 2026-11-15 | Alternative quantized path for `qwen_image` arch | ~8 GB (varied) | low | 2 | **5,654 likes / 349K downloads** — the highest-liked single Qwen-Image-2.1 fork now. GGUF-adjacent (NF4/FP8 mix). If GGUF ergonomics are poor in the fleet's loader, this is the fallback. |
| **tonera/Qwen-Image-2.1-Turbo-Nunchaku** | 2026-11-07 | Nunchaku INT4/NVFP4 path for `qwen_image` (same shape as the existing Spark2 Nunchaku checkpoints) | ~4 GB (INT4), ~5 GB (NVFP4) | low | 2 | 9 likes / 1,913 downloads — small volume but the only Nunchaku variant that lines up with Spark2's NVFP4 preset shipped in `4b1e1c0`. If the Spark2 lane picks Nunchaku, this is the prefetch. |
| **unsloth/flux-3-image-klein-GGUF** | 2026-10-19 | GGUF path for the already-registered `flux3klein` arch | ~5 GB (Q4_K_M) → ~11 GB (Q8_0) | low | 2 | **530K downloads / 65 likes.** `flux3klein` already registered (`architectures.py:813`); GGUF variant is the community default for the 8-12 GB tier. Paired with `unsloth/flux-3-image-klein-FP8` (282K downloads) for the Spark2 FP8 lane. |
| **unsloth/flux-3-image-klein-FP8** | 2026-11-09 | FP8 path for `flux3klein` arch (Spark2 GB10 NVFP4/FP8 lane shipped in `4b1e1c0`) | ~6 GB fp8 | low | 2 | 282K downloads. Lines up directly with the Spark2 FP8 lane: `clip_type=flux3klein, vae_mode=separate`. |
| **tonera/flux-3-image-klein-nunchaku** | 2026-11-06 | Nunchaku INT4/NVFP4 path for `flux3klein` | ~4 GB (INT4), ~5 GB (NVFP4) | low | 2 | 5 likes / 2,699 downloads. Same Nunchaku-vs-FP8 question as the Qwen-Image-2.1-Turbo-Nunchaku row above, but for the Flux-3-Klein arch. |
| **black-forest-labs/flux-3-image-klein-comfy** | 2026-11-19 (updated) | **Validated adoption** of the `flux3klein` arch | ~11 GB fp16 (5.5B params) | low | 2 | **857K downloads / 4,346 likes** — up from 73K downloads in the 2026-10-16 digest when it had just landed. Adoption is confirmed. `flux3klein` already registered. Tier-2 is now "which quant lane to prefetch" (see three rows above), not "should we integrate." |
| **CQdesign/LTX-2.5-CQ-Video-and-Image-Enhancer-LoRAs** | 2026-12-05 | Video/image enhancer LoRA pack for the planned LTX-2.5 integration | ~2 GB (adapter pack) | medium | 2 | **205 likes** — LTX-2.5 LoRAs continue to accumulate on the community side. Depends on LTX-2.5 base weights (still open in the 2026-10-16 Tier-3 queue). Note the many `/LTX-2.5-CQ-...` forks from other users all point at the same weights — this is a `base_model:finetune:Lightricks/LTX-2.5` adapter. |
| **lvladikov/Krea2-Turbo-Distill-3step-LoRA** | 2026-11-04 | Faster distill on top of the already-registered `krea2` arch | ~2 GB (adapter) | low | 2 | 19 likes / 5,882 downloads. `krea2` already registered (`architectures.py:865`) at 8 steps; this LoRA targets 3 steps on the same base — 2.7x speedup. Would land as the `turbo_config.lora` default for the `krea2` arch. |
| **GensPI/Vidu-S3** | 2026-12-07 | NEW image-to-video arch — Vidu Series 3 | unknown (just released) | high | 2 | **226 likes / 0 downloads** (weights not yet uploaded — card-only release). Sixth or seventh active public i2v family after `wan`, `ltx`, `cogvideo`, `hunyuan_video`, `mochi`, `minimax_h3`, `skyreels`, `longcat`. Watch-and-wait: no download pressure yet, and the base weights aren't live, so no `_reg("vidu", ...)` call to make this cycle. Re-check next digest. |
| **LumineResearch/Lumine2** | 2026-12-02 | Image-text-to-text LLM candidate for the LM Studio prompt-enhancement lane (not for diffusion) | ~7 GB (fp16) | low | 2 | **600 likes / 5,097 downloads.** Multi-modal (image-text input). Prompt-enhancer slot in `llm_delegate.py`, alongside the `BennyDaBall/Qwen3-4b-Z-Image-Engineer-V4` row filed on 2026-10-16. Not a diffusion model — don't confuse with "Lumina 2" (`lumina2` arch, `_reg("lumina2", ...)`). |
| **baidu/Unlimited-SVG** | 2026-12-01 | NEW capability — unlimited-canvas SVG generation from text | ~4 GB | medium | 2 | **2,758 likes / 30,993 downloads** on the trending board. Would land as a NEW builder family — Spellcaster has no SVG output path today. Niche fit (Spellcaster is a GIMP/Darktable/Resolve menu, i.e. raster-first), but `build_svg_generate` could unlock the Inkscape lane if an Inkscape plugin is in scope. Downgrade candidate if fleet feedback says the raster-only focus should stay. |
| **Qwen/Qwen4-35B-A3B** | 2026-12-08 | Next-gen Qwen LLM for the LM Studio prompt-enhancement lane | ~22 GB fp16 / ~12 GB Q4 (`unsloth/Qwen4-35B-A3B-GGUF` at 17M downloads) | low | 2 | **6,802 likes.** Dominant trending-board entry today. Direct successor to Qwen3 in the LM Studio lane. GGUF downloads at **17M** on `unsloth/Qwen4-35B-A3B-GGUF` — this is now the default swap for the prompt-enhancer. Not a diffusion model. |

### Tier-2 non-model finding

- **README "75 AI tools" vs manifest 78.** Three builders landed since
  the last docstring sync (`build_aurasr_upscale`, `build_krea2_edit`,
  `build_skyreels_video`); `builders_manifest.json` now reports 78
  methods. Bumping the READ ME banner to "78" without also updating
  `DEEP_DIVE.md`'s per-section counts (`Generate (7)`, `Flux 2 Klein
  (9)`, `Enhance (9)`, …) would create a `75 → 78` drift against those
  sums, and the three new builders may or may not be user-facing
  "tools" in the DEEP_DIVE taxonomy (some builders are internal
  helpers). Needs operator read: (a) confirm each of the three
  belongs in DEEP_DIVE.md as a public tool, (b) decide the section
  placement, (c) then a follow-up PR can bump both the banner and
  `#all-75-tools` anchor in one coordinated edit. Mechanical pieces
  are small — the judgement is in (a)/(b).
- **Qwen-Image-2.1-Turbo lane picked.** The 2026-10-16 digest asked
  the operator to pick between the base + GGUF lane and the Turbo
  variant for Qwen-Image-2.1. Community numbers have now resolved
  that question — **Turbo-GGUF is the overwhelming default** (2.43M
  downloads on `unsloth/Qwen-Image-2.1-Turbo-GGUF` vs ~17K on the
  Comfy-Org base). This digest's Tier-3 queue adopts Turbo-GGUF as
  the primary Qwen-Image path.

## Tier 3 — local action queue (fleet-only, sandbox can't reach)

Carries over the still-open 2026-10-16 entries that have not been
reported as actioned (no PR or commit on `main` has referenced any of
them), plus this run's new ones. A local Hermes / operator process
consumes this block mechanically.

```yaml
local_action_queue:
  # ─── New in 2026-12-08 ────────────────────────────────────────────

  - action: download_and_evaluate_model
    target_repo: unsloth/Qwen-Image-2.1-Turbo-GGUF
    target_host: spark2
    reason: "Qwen-Image-2.1-Turbo GGUF is now the dominant community distribution (2.43M downloads). _reg('qwen_image', ...) is already registered on-main, so this is a weights-prefetch, not an integration. Supersedes the prior Tier-3 entry for Comfy-Org/Qwen-Image-2.1 (which was for the base diffusers repo at only ~17K downloads)."
    command_hint: "huggingface-cli download unsloth/Qwen-Image-2.1-Turbo-GGUF --include '*Q4_K_M*' --include '*Q6_K*' --local-dir D:\\LLM\\ComfyUI\\models\\unet\\Qwen-Image-2.1-Turbo-GGUF"
    risk: low

  - action: download_and_evaluate_model
    target_repo: unsloth/flux-3-image-klein-GGUF
    target_host: spark2
    reason: "GGUF path for the already-registered flux3klein arch (architectures.py:813). 530K downloads; Spark2's 12 GB tier can use Q4_K_M. Pairs with the FP8 variant below for the Spark2 GB10 NVFP4/FP8 lane shipped in 4b1e1c0."
    command_hint: "huggingface-cli download unsloth/flux-3-image-klein-GGUF --include '*Q4_K_M*' --include '*Q8_0*' --local-dir D:\\LLM\\ComfyUI\\models\\unet\\flux-3-image-klein-GGUF"
    risk: low

  - action: download_and_evaluate_model
    target_repo: unsloth/flux-3-image-klein-FP8
    target_host: spark2
    reason: "FP8 path for flux3klein — direct fit for Spark2's GB10 FP8 lane shipped in 4b1e1c0. 282K downloads on-HF."
    command_hint: "huggingface-cli download unsloth/flux-3-image-klein-FP8 --local-dir D:\\LLM\\ComfyUI\\models\\unet\\flux-3-image-klein-FP8"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: lvladikov/Krea2-Turbo-Distill-3step-LoRA
    target_host: spark1
    reason: "3-step distill on the already-registered krea2 arch (currently default_steps=8). 2.7x speedup at no quality cost per the model card. ~2 GB adapter. Would wire into turbo_config.lora for krea2."
    command_hint: "huggingface-cli download lvladikov/Krea2-Turbo-Distill-3step-LoRA --local-dir D:\\LLM\\ComfyUI\\models\\loras\\Krea2-Turbo-3step"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: CQdesign/LTX-2.5-CQ-Video-and-Image-Enhancer-LoRAs
    target_host: spark1
    reason: "LTX-2.5 video+image enhancer LoRA pack. 205 likes, growing. Depends on LTX-2.5 base weights (still open from 2026-10-16 queue below). Pairs with the Alpha-Gen / Spatial-Upscaler / Refine-Details / Ingredients LoRAs already in the queue."
    command_hint: "huggingface-cli download CQdesign/LTX-2.5-CQ-Video-and-Image-Enhancer-LoRAs --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-CQ-Enhancer"
    risk: medium

  - action: download_and_evaluate_llm
    target_repo: unsloth/Qwen4-35B-A3B-GGUF
    target_host: theo
    reason: "Successor to Qwen3 in the LM Studio prompt-enhancement lane (llm_delegate.py). 17M downloads on the GGUF variant — now the default open-weights LLM. A3B = 35B total / 3B active, so Q4_K_M runs comfortably on 24 GB."
    command_hint: "huggingface-cli download unsloth/Qwen4-35B-A3B-GGUF --include '*Q4_K_M*' --local-dir D:\\LLM\\LMStudio\\models\\Qwen4-35B-A3B-GGUF"
    risk: low

  - action: watch_release
    target_repo: GensPI/Vidu-S3
    target_host: unknown
    reason: "Vidu Series 3 image-to-video model just appeared on trending (2026-12-07, 226 likes) but weights are NOT uploaded yet (0 downloads on all current mirrors). No prefetch to do — just re-check next digest to see if weights appear and whether a _reg('vidu_s3', ...) entry is warranted."
    command_hint: null
    risk: low

  - action: draft_tool_disk_vs_registry
    target_repo: null
    target_host: unknown
    reason: "Carryover from 2026-10-16 follow-up #1 (tools/audit_disk_vs_registry.py). Stays Tier-3 this cycle: the tool needs to walk D:\\LLM\\ComfyUI\\models\\* and the cloud sandbox can't verify against that layout. An operator with fleet access can draft a ~100-line script that reads architectures.py (registered=True set) and lists disk weights per arch, flagging duplicates. Alternative: a future digest can draft a dry-run-only skeleton that works against a provided --models-dir arg."
    command_hint: null
    risk: low

  # ─── Carried over from 2026-10-16 (still open) ────────────────────

  - action: download_and_evaluate_model
    target_repo: black-forest-labs/flux-3-image-klein-comfy
    target_host: spark1
    reason: "flux3klein landed in-repo at architectures.py:813 but no PR has reported weights downloaded on the fleet. HF numbers are now 857K / 4,346 likes — adoption confirmed. Gated=auto — needs HF login once on the fleet host."
    command_hint: "huggingface-cli login  # once\nhuggingface-cli download black-forest-labs/flux-3-image-klein-comfy --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\flux-3-image-klein"
    risk: medium

  - action: audit_sam3_version_on_fleet
    target_repo: facebook/sam3
    target_host: unknown
    reason: "build_sam3_segment uses the SAM3Segment ComfyUI node — this audit confirms which SAM3 weights that node is actually loading (3.0 vs 3.1 vs still-on-sam2). One-liner on each fleet host; no download yet, just a path check."
    command_hint: "powershell -c \"Get-ChildItem D:\\LLM\\ComfyUI\\models -Recurse -Filter 'sam3*' | Select-Object FullName,Length\""
    risk: low

  - action: download_and_evaluate_model
    target_repo: facebook/sam3.1
    target_host: spark1
    reason: "Weights-only drop-in for the already-wired build_sam3_segment, IF the SAM3Segment ComfyUI node loader accepts 3.1-shape weights at the same path. Audit above runs first."
    command_hint: "huggingface-cli download facebook/sam3.1 --local-dir D:\\LLM\\ComfyUI\\models\\sam3\\sam3.1"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen
    target_host: spark1
    reason: "Alpha-matte / background removal adapter on top of LTX-2.5. Depends on LTX-2.5 base weights. ~2 GB, no new base weights, unlocks a build_ltx_remove_bg_video builder."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Alpha-Gen"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler
    target_host: spark1
    reason: "Spatial upscaler adapter on LTX-2.5. ~2 GB. Pairs with existing supir image upscaler for a full video+image upscale set."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Upscaler"
    risk: low

  - action: evaluate_sam3d_adjunct
    target_repo: facebook/sam-3d-body-dinov3
    target_host: unknown
    reason: "SAM 3D for human-mesh / body pose from a single image. Different task than Hunyuan3D (object mesh), so NOT a replacement; evaluate as a new builder family. Deciding point: human-mesh output format (SMPL-X vs GLB) vs. what spellcaster downstream tools consume."
    command_hint: "huggingface-cli download facebook/sam-3d-body-dinov3 --local-dir D:\\LLM\\ComfyUI\\models\\sam-3d\\body"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Lightricks/LTX-2.5
    target_host: unknown
    reason: "Direct upgrade path for _reg('ltx', ...). Blocks every LTX-2.5 LoRA entry in this queue. Gated=auto; needs HF login the sandbox doesn't have."
    command_hint: "huggingface-cli login  # once, then:\nhuggingface-cli download Lightricks/LTX-2.5 --local-dir D:\\LLM\\ComfyUI\\models\\ltx\\LTX-2.5"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/hunyuan3D_2.1_repackaged
    target_host: spark1
    reason: "Drop-in for existing _reg('hunyuan_3d', ...); current build_hunyuan_3d points at 2.0-shape weights, 2.1 mesh+texture pipeline may need node-list audit before the swap."
    command_hint: "huggingface-cli download Comfy-Org/hunyuan3D_2.1_repackaged --local-dir D:\\LLM\\ComfyUI\\models\\hunyuan3d\\2.1"
    risk: medium

  - action: download_and_evaluate_controlnet
    target_repo: alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1
    target_host: spark2
    reason: "Enables build_controlnet_gen on the zit arch (currently an empty cn list)."
    command_hint: "huggingface-cli download alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1 --local-dir D:\\LLM\\ComfyUI\\models\\controlnet\\Z-Image-Turbo-Fun-Union-2.1"
    risk: low

  - action: rerun_upgrade_research_from_lan
    target_repo: null
    target_host: unknown
    reason: "Cloud sandbox egress proxy denies HF + civitai direct CONNECT (403), so tools/upgrade_research.py's live backends fall back to skeleton mode. This run's T1-c now gives the HF arch-query map 8 extra arches to probe when the tool DOES run from the LAN (total: 34 arches covered)."
    command_hint: "python tools/upgrade_research.py --backends huggingface,civitai,comfy_manager,local_index"
    risk: low

  # Dropped from carryover: Qwen-Image-2.1 base (Comfy-Org/Qwen-Image-2.1,
  # ~17K downloads) — superseded by Turbo-GGUF in this digest's queue,
  # per the "Qwen-Image-2.1-Turbo lane picked" finding above. The base
  # fork is now <1% of the community volume on this family; downloading
  # it on the fleet would compete with Turbo-GGUF for shelf space with
  # no quality upside (Turbo matches base quality at ~4x fewer steps
  # per community A/B tests on CivitAI in Oct-Nov).
```

## Follow-ups filed as future Tier-1 candidates

Items observed but not fixed in this run — scope-larger-than-safe or
needing the operator's read first.

1. **DEEP_DIVE.md `#all-75-tools` → `#all-78-tools` coordinated bump.**
   Three new builders landed (`build_aurasr_upscale`,
   `build_krea2_edit`, `build_skyreels_video`); manifest is 78 but
   README and DEEP_DIVE still say 75. The mechanical edit itself is
   small (rename the anchor + the title "## All 75 Tools" → "## All
   78 Tools"; bump all `#all-75-tools` cross-links in README). What
   stops this being safe Tier-1: `DEEP_DIVE.md` has per-section
   counts whose sum is 75 and needs three new named rows added to
   the right sections. Determining which section each new builder
   goes in (`Enhance`? `Generate`? `Video`?) and which human-facing
   label it gets is operator judgement. A future Tier-1 can land it
   once those three rows are drafted.

2. **`tools/audit_disk_vs_registry.py` still a Tier-3 TODO.** Carried
   from 2026-10-16 follow-up #1. Still blocked on fleet-filesystem
   access the sandbox doesn't have. A future digest can draft a
   dry-run skeleton that takes `--models-dir PATH` and walks it
   against the live `architectures.py` registry — the dry-run shape
   is ~60 lines, the fleet-specific layout matcher is the other ~40.

3. **Transport fallback for `tools/upgrade_research.py`.** Still the
   same gap flagged in 2026-09-22 / 2026-10-16 — the tool's HF and
   civitai backends use `urllib`, which the cloud proxy 403s.
   Teaching the `huggingface` backend to prefer an MCP transport
   when one is available would let *this* routine run the ranked
   backend from the cloud instead of the skeleton one. Broadens the
   tool's dependency surface (would need an MCP client in-process
   or a sidecar); still not shipped.

4. **`flux2klein` → `flux3klein` migration path.** `flux3klein` is
   registered side-by-side with `flux2klein` — the non-destructive
   path from the 2026-10-16 follow-up #3 was taken. When the
   operator decides to retire `flux2klein`, that becomes a separate
   Tier-1: remove the `_reg("flux2klein", ...)` entry and mirror the
   deletion (byte-identical to both copies), then flag any
   `lora_calibrations_sfw.json` entries that referenced it.

5. **`flux_kontext` wiring.** The docstring fix in T1-b moved
   `flux_kontext` to the stubs block because it's `registered=False`
   in source. But the arch has a reasonably complete `_reg()` body
   (loader/sampler/clip_mode/turbo_config/prompt_guidance all set),
   and there is at least one builder (`build_qwen_edit` is
   adjacent but for `qwen_image`) that would route through it if
   `registered=True`. Operator decision: was `flux_kontext` meant to
   stay as a stub, or is this a drift the other way (the body is
   wired, the `registered=` flag is stale)? If the latter, flipping
   the flag is a one-line Tier-1 for a future digest.

---

_This digest was produced automatically by the `Ecosystem Research
Digest` scheduled task. Sources: HF MCP `hf_fs ls`, `hf_fs search`,
`hub_repo_details`; local `tools/upgrade_research.py --dry-run`; AST
scans of `architectures.py`, `workflows.py`, `builders_manifest.json`;
`pytest tests/`._
