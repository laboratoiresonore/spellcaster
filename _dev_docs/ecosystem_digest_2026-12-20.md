# Ecosystem digest — 2026-12-20

Every-48h cloud-side research + maintenance sweep. Baseline:
`origin/main` (sha `b7d82d1`). Branch: `claude/adoring-allen-5mtznz`.

## Delivery notes

- **Previous digest cadence.** Prior ecosystem digest (2026-10-16) is on
  disk; its own baseline (sha `ecf4249`) is now ~65 days behind current
  `main`, and `main` has advanced through LoRA-research / dispatch /
  Hermes-ops commits in the interim. No in-flight ecosystem-digest PR
  was found for this run to stack on — treating this as a clean
  single-PR run.
- **Routine health.** `tools/upgrade_research.py` is present and
  `--dry-run` exits `0` with `4 proposals from 5 backends`, methods in
  scope now `78` (was `75` at the time of the 2026-10-16 digest). No
  skeleton draft needed this run.
- **Egress posture unchanged.** The cloud sandbox still cannot CONNECT
  directly to `huggingface.co` / `civitai.com`, so the live
  `backend_huggingface` / `backend_civitai` paths of
  `tools/upgrade_research.py` return nothing from here; Hugging-Face
  MCP (`hf_fs`, `hub_repo_details`) is the live research path and was
  used this run. ~8 MCP calls spent of the ~25 soft budget.
- **Gmail / Google-Drive MCP** — not called this run; the digest is
  delivered as the PR itself.
- **Leak-check CI** — scanned current `HEAD` tree with the canonical
  pattern list from `.githooks/leak-patterns`; **clean** (local
  reproduction of the workflow's `git grep` returned exit `0` with no
  hits).

## Tier 1 — fixes applied in this commit

Every finding here is a **safe, mechanical, in-repo change** whose fix
is in this branch and whose regression suite passes (`pytest tests/` →
57/57; prior digest reported 52 — three new test modules have landed
since).

### T1-a `README.md`: front-page status is two months stale

Hero banner read `📣 Status — October 2026`; today is 2026-12-20.
Bumped to `📣 Status — December 2026`. News/Focus/Next copy left
as-is (all still describes past-tense "landed" items that remain true
today).

### T1-b `README.md`: AI-tool count claim trails the actual builder manifest

Tagline still said `75 AI tools, one menu.` while
`python tools/build_builders_manifest.py` currently reports `wrote …
(78 methods)`. Bumped to `78 AI tools, one menu.` — the number comes
from `builders_manifest.json`, so this is a mechanical sync against
source-of-truth, not a judgement call.

### T1-c `architectures.py` docstring: enumeration + date (both mirror copies)

Both `comfyui-spellcaster/spellcaster_core/architectures.py` and
`plugins/gimp/comfyui-connector/spellcaster_core/architectures.py`
carried the module-level
`SUPPORTED ARCHITECTURES (as of October 2026):` block, listing **21
fully-registered** archs while the registry on disk is **29
fully-registered `_reg()` entries** (+ 6 stubs = 35 total). The
2026-10-16 digest's expansion caught the gap at the time but new archs
have landed since: `flux2dev`, `flux3klein`, `krea2`, `qwen_image`,
`minimax_h3`, `skyreels`, `longcat`, `aurasr`.

Downgraded this to Tier-1 and shipped now because:

- The split between fully-wired and stub is unambiguous — each `_reg()`
  call carries `registered=True` or `registered=False` explicitly, no
  judgement needed. 
- The enumeration is docstring-only; the registry itself remains
  source-of-truth.
- Mirror-drift stays byte-identical: identical edit applied to both
  copies, `python tests/mirror_drift.py` → `OK: 32/32  DRIFT: 0`.

Bumped the header to `(as of December 2026):` and expanded the list
with the 8 new archs under their correct sections (Image:
`flux2dev`/`flux3klein`/`krea2`/`qwen_image`; Video: `minimax_h3`/
`skyreels`/`longcat`; Other: `aurasr`).

### T1-d `tools/upgrade_research.py`: HF arch-query map missing 8 archs

`_HF_ARCH_QUERIES` had entries for 27 archs but 8 of the 29
fully-registered arches have no mapping — same failure mode the
2026-10-16 digest's T1-c caught, just reproduced by the newer
registrations. Added mappings for: `flux2dev`, `flux3klein`, `krea2`,
`qwen_image`, `minimax_h3`, `skyreels`, `longcat`, `aurasr`. Also
broadened the existing `wan` entry to pick up `wan-2.5` (mentioned in
HF listings) and the existing `ltx` entry to include `ltx-2.5`.

Also bumped the stale method-count claim in the module docstring from
`75 as of 2026-10-16` → `78 as of 2026-12-20`.

Verification: `python tools/upgrade_research.py --dry-run` still exits
`0`, `4 proposals from 5 backends`; `pytest tests/` → `57 passed`.

**Verification of T1-a through T1-d**

- `pytest tests/` — `57 passed in 6.98s`.
- `python tools/upgrade_research.py --dry-run` — exit `0`, same shape
  as before the arch-query map expansion.
- `python tests/mirror_drift.py` — `OK: 32/32   DRIFT: 0`.
- `python tools/build_builders_manifest.py` — `wrote … (78 methods)`;
  no manifest regen required (count unchanged, file is up to date).
- Local reproduction of `.github/workflows/leak-check.yml`'s
  `git grep` — exit `0` (clean).

## Tier 2 — model-integration candidates (need human VRAM/quality/risk call)

Sourced via Hugging-Face MCP (`hf_fs ls hf://models/trending`,
`search`, `hub_repo_details`). Numbers below are the HF report at
the time of this digest.

| Model | Date | Replaces / adds | VRAM (fp16) | Risk | Tier | Integration notes |
|-------|------|-----------------|-------------|------|------|-------------------|
| **ideogram-ai/Ideogram-4.6-dev-Comfy** | 2026-12-09 | NEW arch `ideogram46` — adds Ideogram's photorealism / typography track that no current arch covers | ~12 GB fp16 (est.) | medium | 2 | 1,411 likes / **492.5K downloads** in ~11 days; the `-Comfy` variant is `diffusion-single-file` → drops straight into `ComfyUI/models/checkpoints/`. Gated=auto on HF, so a fleet host needs `huggingface-cli login`. Would land as a new `_reg("ideogram46", …)` + `build_ideogram*` family. Ideogram's typography / in-image-text quality is a hole in the current roster worth filling. Companion repos already on HF: `Ideogram-4.6-dev-fp8` (official fp8), `Abiray/Ideogram-4.6-dev-GGUF`, `akhaliq/Ideogram-4.6-dev-TurboTime` (fast distill). |
| **apple/FLiTo** | 2026-12-17 | NEW capability — single-image → 3D Gaussian-splat (different pipeline than `hunyuan_3d`'s mesh output) | ~4–6 GB (MLX/ml-flito, size not fully disclosed) | medium | 2 | 590 likes in 3 days, 8 demo Spaces already published. License is Apple's AMLR (research-only in some clauses — worth a license-review pass before Spark storage). Would land as a NEW `sam3d`-style builder family rather than replacing `hunyuan_3d`: output format (Gaussian splat vs. textured mesh) is incompatible, so the two are complements, not substitutes. Deliberately kept as Tier-2 because of the license question + no live download number yet. |
| **MiniMaxAI/MiniMax-H3** (base) | 2026-11-24 | Weights-swap confirmation for the already-registered `minimax_h3` arch at `architectures.py:1336` | ~16 GB fp16 (video) / ~10 GB fp8 | low | 2 | **7,508 likes / 6.87M downloads** on the base repo; **36M downloads** on `Comfy-Org/MiniMax-H3`; **3.55M on `unsloth/MiniMax-H3-GGUF`**; **2.53M on `sfumato-ai/MiniMax-H3-INT4`**. The arch stub is wired in Spellcaster but operator verification needed: does the fleet currently hold the Comfy-Org packaging or the base MiniMaxAI packaging? Both work as drop-ins for the registered `clip_name` / `vae_name` in `extra={}`. One-line audit for the operator. |
| **Comfy-Org/MiniMax-H3-Image** | 2026-12-09 | NEW capability — MiniMax-H3's image-only mode (currently the registered `minimax_h3` is video-only, supported_methods=`("video_gen","video_img2video")`) | ~10 GB fp16 (image half of H3) | medium | 2 | 597 likes / **5.24M downloads** in ~11 days. Would land as either (a) a new `supported_methods` tuple on the existing `_reg("minimax_h3", …)` (adding `"txt2img"`/`"img2img"`) or (b) a separate `_reg("minimax_h3_image", …)` alias — depends on whether the operator wants one arch handle for both modes or two. |
| **black-forest-labs/flux-3-image-klein-comfy** | 2026-11-19 | Confirmed-adopted base for the already-registered `flux3klein` arch | ~11 GB fp16 (5.5B params, distilled) | low | 2 | **5,368 likes / 1.01M downloads** on the Comfy-Org packaging; the 2026-10-16 digest filed this when it had just 374 likes / 22K downloads. The arch is now registered in spellcaster but the fleet may not have the weights yet — operator audit: is Spark1/Spark2 already serving `flux3klein` or still falling back to `flux2klein`? Companion quantizations: `unsloth/flux-3-image-klein-GGUF` (**790K dl**), `unsloth/flux-3-image-klein-FP8` (**383K dl**). |
| **Comfy-Org/Qwen-Image-2.1** | 2026-10-29 | Confirmed packaging for the already-registered `qwen_image` arch | ~12 GB fp8 / ~20 GB fp16 (Qwen-Image-2.1 is ~14B params) | low | 2 | 1,402 likes / **10.24M downloads** — the dominant Qwen-Image packaging on the Hub. The arch is registered in spellcaster; this row is the fleet-download confirmation for the operator. Also note `unsloth/Qwen-Image-2.1-GGUF` (1.45M dl) and `unsloth/Qwen-Image-2.1-Turbo-GGUF` (2.62M dl) for 12-GB-tier hosts. |
| **Comfy-Org/Qwen-Image-Edit** (plus **lightx2v/Qwen-Image-Edit-2511-Lightning**) | 2026-09-23 / 2026-10-16 | NEW capability on top of `qwen_image` — instruction-edit variant | ~12 GB fp16 | low | 2 | Edit base: 533 likes / 2.41M dl. Lightning distill: 552 likes / 694K dl. Qwen-Image-Edit is to Qwen-Image what Flux-Kontext is to Flux — a natural-language edit model. Would land as `build_qwen_image_edit` alongside the planned `build_qwen_image_*` family. |
| **Lightricks/LTX-2.5** (base) | 2026-11-26 | Base weights for the planned `ltx` 2.5 bump the 2026-10-16 digest filed — now confirmed trending | ~22 GB fp16 (22B params) | medium | 2 | **16,455 likes / 3.42M downloads** — #11 on the current trending board. The 2026-10-16 digest filed the LTX-2.5 LoRA family (Pixel-Spatial-Upscaler, Refine-Details, Ingredients, Remove-BG) assuming the fleet would land 2.5. If the operator hasn't yet, this is now the strongest candidate on the board. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Colorization** | 2026-11-26 | NEW capability — video colorization adapter | ~2 GB (adapter) | low | 2 | 27 likes / **167.4K downloads**. Would land as `build_ltx_colorize_video` once the `ltx` 2.5 base is on the fleet. Lightricks-published, same license + distribution contract as base 2.5. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render** | 2026-11-26 | NEW capability — layout-image → rendered video (camera-control adapter) | ~2 GB (adapter) | low | 2 | 239 likes / 64.6K downloads. Would land as `build_ltx_layout_to_video`, filling a gap the current roster has no arch for (storyboard → video). |
| **Comfy-Org/Hunyuan-3D-2.1** | 2026-10-28 | Weights-swap for the registered `hunyuan_3d` arch at `architectures.py:1286` | ~3 GB | low | 2 | 42 likes / **1.3M downloads** — the dominant Hunyuan3D-2.1 packaging. The arch is registered; this row is the fleet-download confirmation. Hunyuan3D-2.0 shape and 2.1 shape are compatible with the same Comfy loader, so this is a weights-only operator audit: is the fleet on 2.0 or 2.1? |
| **meituan-longcat/LongCat-Video-Avatar-1.6** | 2026-11-13 | Version-bump for the registered `longcat` arch | ~16 GB (matches base WAN video) | low | 2 | 396 likes / 12.3K downloads on the 1.6 upstream. `Comfy-Org/LongCat-Video-Avatar` (31 likes, **146K dl**) is the Comfy packaging the fleet likely uses. Operator audit: is the registered `longcat` arch currently resolving 1.5 or 1.6 weights at the Comfy model-dir path? |

### Tier-2 non-model finding

- **Dispatch-package / LoRA-metadata cadence vs. digest cadence.** The
  60-day gap between the 2026-10-16 digest and this one isn't the
  routine firing late — the project has moved through ~15 LoRA /
  dispatch / provenance commits in the interim that aren't ecosystem
  research. If the operator wants more frequent ecosystem sweeps, the
  routine's 48h cadence is already configured; if the 2026-09-22
  digest's "backlog visibility" note (merge-queue draining slower
  than digest cadence) is still the reason runs are being skipped,
  this is still the right call — but worth re-checking that the
  routine isn't silently failing somewhere upstream (no evidence it
  is, just flagging the pattern).

## Tier 3 — local action queue (fleet-only, sandbox can't reach)

Carries over the still-open 2026-10-16 entries that have not been
reported as actioned, plus this run's new ones. A local Hermes /
operator process consumes this block mechanically.

```yaml
local_action_queue:
  # ─── New in 2026-12-20 ────────────────────────────────────────────

  - action: download_and_evaluate_model
    target_repo: ideogram-ai/Ideogram-4.6-dev-Comfy
    target_host: spark1
    reason: "Ideogram 4.6 Dev is a trending new image-to-image arch with 1,411 likes / 492.5K downloads in 11 days. The -Comfy variant is diffusion-single-file so it drops into ComfyUI/models/checkpoints/ with no diffusers-pipeline plumbing. Gated=auto on HF — needs huggingface-cli login on the fleet host once. Fills the Ideogram-style typography / in-image-text hole the current roster has no arch for."
    command_hint: "huggingface-cli login && huggingface-cli download ideogram-ai/Ideogram-4.6-dev-Comfy --local-dir D:/LLM/Ideogram-4.6-dev"
    risk: medium

  - action: license_review_before_download
    target_repo: apple/FLiTo
    target_host: unknown
    reason: "Apple AMLR license — may limit production use (research-only in some clauses). Before any Spark storage decision, the operator should read the LICENSE file and classify this as Allowed / Research-only / Blocked. 590 likes in 3 days signals strong momentum but license risk > usage risk here."
    command_hint: "huggingface-cli download apple/FLiTo LICENSE README.md --local-dir /tmp/flito-license && review /tmp/flito-license/LICENSE"
    risk: medium

  - action: download_base_weights
    target_repo: Lightricks/LTX-2.5
    target_host: spark2
    reason: "LTX-2.5 base weights — 16,455 likes / 3.42M downloads, #11 trending. Unlocks the 4 Tier-2 LTX-2.5-22b-IC-LoRA-* adapters already filed (Pixel-Spatial-Upscaler, Refine-Details, Ingredients, Remove-BG from 2026-10-16) plus the 2 new ones in this digest (Colorization, Layout-To-Render). Gated=auto, ~22GB."
    command_hint: "huggingface-cli login && huggingface-cli download Lightricks/LTX-2.5 --local-dir D:/LLM/LTX-2.5"
    risk: medium

  - action: download_weights_for_registered_arch
    target_repo: black-forest-labs/flux-3-image-klein-comfy
    target_host: spark1
    reason: "The flux3klein arch is already _reg()'d in architectures.py:813 but the fleet may not have the weights yet. 5,368 likes / 1.01M downloads — this is now the dominant Flux 3 packaging on the Hub."
    command_hint: "huggingface-cli login && huggingface-cli download black-forest-labs/flux-3-image-klein-comfy --local-dir D:/LLM/flux-3-image-klein"
    risk: low

  - action: audit_current_weights_version
    target_repo: Comfy-Org/MiniMax-H3
    target_host: theo
    reason: "The minimax_h3 arch is registered in Spellcaster (architectures.py:1336). Comfy-Org packaging has 36M downloads; base MiniMaxAI/MiniMax-H3 has 6.87M. Operator audit: which is currently resolved at Comfy's model-dir path? Need confirmation before shipping a workflow builder that assumes a specific layout."
    command_hint: "ls -lh D:/ComfyUI/models/diffusion_models/MiniMax-H3/ && cat D:/ComfyUI/models/diffusion_models/MiniMax-H3/version.txt 2>/dev/null"
    risk: low

  - action: audit_current_weights_version
    target_repo: Comfy-Org/Hunyuan-3D-2.1
    target_host: theo
    reason: "The hunyuan_3d arch is registered in Spellcaster (architectures.py:1286). Comfy-Org/Hunyuan-3D-2.1 has 1.3M downloads and shares the same loader shape as 2.0 (also 234K dl). Operator audit: is the fleet on 2.0 or 2.1? Determines whether a swap is needed or already in place."
    command_hint: "ls -lh D:/ComfyUI/models/diffusion_models/Hunyuan3D-* 2>/dev/null"
    risk: low

  - action: download_weights_for_registered_arch
    target_repo: Comfy-Org/MiniMax-H3-Image
    target_host: spark2
    reason: "NEW mode of the already-registered minimax_h3 arch — currently registered for video-only (supported_methods=('video_gen','video_img2video')). Image mode has 5.24M downloads in 11 days. Decide: extend the existing _reg() tuple with ('txt2img','img2img'), or add a separate _reg('minimax_h3_image', ...)."
    command_hint: "huggingface-cli download Comfy-Org/MiniMax-H3-Image --local-dir D:/LLM/MiniMax-H3-Image"
    risk: medium

  - action: version_bump_check
    target_repo: meituan-longcat/LongCat-Video-Avatar-1.6
    target_host: theo
    reason: "The registered longcat arch currently resolves whatever weights the fleet has at D:/ComfyUI/models/diffusion_models/LongCat-Video-Avatar/. Upstream 1.6 landed 2026-11-13 (396 likes). Operator audit: is the fleet on 1.5 or 1.6? Weights are drop-in compatible."
    command_hint: "ls -lh D:/ComfyUI/models/diffusion_models/LongCat-Video-Avatar/ && grep -r 'version' D:/ComfyUI/models/diffusion_models/LongCat-Video-Avatar/ 2>/dev/null | head"
    risk: low

  # ─── Carried from 2026-10-16 (still open, unchanged) ─────────────

  - action: download_and_evaluate_model
    target_repo: Qwen/Qwen-Image-2.1-Turbo
    target_host: spark1
    reason: "Turbo distill of Qwen-Image-2.1. 923 likes on base repo; community volume (Viggle/Qwen-Image-2.1-viggle-turbo 494K dl, AtomicChat/... 328K dl, unsloth/...-Turbo-GGUF 2.62M dl now) signals the turbo variant is where the ComfyUI traffic has gone. If qwen_image lands as the base, wire Turbo in the SAME PR as the few-step default for the 12-GB tier."
    command_hint: "huggingface-cli download Qwen/Qwen-Image-2.1-Turbo --local-dir D:/LLM/Qwen-Image-2.1-Turbo"
    risk: medium

  - action: version_bump_check
    target_repo: facebook/sam3.1
    target_host: theo
    reason: "Pre-existing build_sam3_segment (workflows.py:7014) uses the generic SAM3Segment node. 3.1 is a weights-only swap IF the installed node loader accepts it. Operator check: does the SAM3Segment node at the Comfy model-dir path resolve 3.1 weights, or does it need a node-pack update?"
    command_hint: "python -c \"from importlib import util; print(util.find_spec('comfyui_sam3'))\" && ls D:/ComfyUI/models/sam/"
    risk: low

  - action: baseline_audit
    target_repo: facebook/sam3
    target_host: theo
    reason: "Is the fleet currently on SAM 3.0 (2.03M dl) or still falling back to SAM 2.x? The 'type hair, select hair' promise in README depends on this. One-line check."
    command_hint: "ls -lh D:/ComfyUI/models/sam/sam_* 2>/dev/null"
    risk: low

  - action: download_adapter
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen
    target_host: spark2
    reason: "Blocked on LTX-2.5 base landing (see new 2026-12-20 entry). Once the base is on the fleet, this adapter unlocks build_ltx_remove_bg_video with no new base weights to download."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen --local-dir D:/LLM/LTX-2.5-adapters/alpha-gen"
    risk: low

  - action: download_adapter
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler
    target_host: spark2
    reason: "Blocked on LTX-2.5 base landing. Would add build_ltx_upscale_video."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler --local-dir D:/LLM/LTX-2.5-adapters/spatial-upscaler"
    risk: low

  - action: download_and_evaluate_model
    target_repo: facebook/sam-3d-body-dinov3
    target_host: spark1
    reason: "541 likes / 8.4K downloads. NEW capability: 3D human-mesh recovery from a single image — different task than Hunyuan3D's object mesh. Decision needed: new sam3d arch or extension of hunyuan_3d? Likely a new arch given the different output type (SMPL body vs. object mesh)."
    command_hint: "huggingface-cli download facebook/sam-3d-body-dinov3 --local-dir D:/LLM/sam-3d-body"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: BennyDaBall/Qwen3-4b-Z-Image-Engineer-V4
    target_host: theo
    reason: "167 likes / 5.4K downloads. LM Studio–loadable prompt enhancer tuned for zit's short-prompt / few-step shape. Wires into llm_delegate.py's existing LM Studio hook as a model-choice option for prompts headed to build_zit_*."
    command_hint: "huggingface-cli download BennyDaBall/Qwen3-4b-Z-Image-Engineer-V4 --local-dir D:/LLM/z-image-prompt-engineer"
    risk: low

  - action: benchmark_vs_existing
    target_repo: Comfy-Org/flux2-dev
    target_host: spark1
    reason: "The flux2dev arch has since been registered in architectures.py:768 — this row is now the fleet-download confirmation. 1.1M downloads / 352 likes. Decision point: is the ~13 GB quality delta over flux2klein worth the extra VRAM on the Spark1 tier?"
    command_hint: "huggingface-cli download Comfy-Org/flux2-dev --local-dir D:/LLM/flux2-dev"
    risk: medium
```

## Corrections to prior operator memory notes

- **None this run.** The 2026-10-16 digest's T1-c expansion of
  `_HF_ARCH_QUERIES` and the architectures.py docstring enumeration
  were correct at the time; this run's T1-c + T1-d continue the same
  pattern for the 8 archs registered since.
