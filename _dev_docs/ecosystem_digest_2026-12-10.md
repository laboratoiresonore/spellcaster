# Ecosystem digest — 2026-12-10

Every-48h cloud-side research + maintenance sweep. Baseline:
`origin/main` (sha `b7d82d1`). Branch: `claude/adoring-allen-k580zr`.

## Delivery notes

- **Previous digest (2026-10-16) landed.** The 2026-10-16 digest's PR
  is part of baseline `main` now (last three merges visible in
  `git log`: `b7d82d1`, `8fdd438`, `efe64d0`). This run starts clean,
  no stacked queue.
- **Routine health.** `tools/upgrade_research.py` is present and
  `--dry-run` executes cleanly (`4 proposals from 5 backends`,
  `Methods in scope: 78`). No skeleton draft needed this run.
- **Arch registry has grown.** Since the 2026-10-16 digest expanded
  the docstring to 27 archs (21 fully-registered + 6 stubs), eight new
  `_reg()` entries have landed on `main`:
  - Image: `flux2dev`, `flux3klein`, `krea2`, `qwen_image`
  - Video: `skyreels`, `longcat`, `minimax_h3`
  - Other: `aurasr`
  All four Tier-1 fixes below follow from this growth.
- **Egress still proxy-walled.** The cloud sandbox's HTTPS proxy
  still denies direct CONNECT to `huggingface.co` / `civitai.com`, so
  the live `backend_huggingface` / `backend_civitai` paths of
  `tools/upgrade_research.py` return skeleton candidates from here.
  Hugging-Face MCP (`hf_fs`, `hub_repo_details`) is the live research
  path. ~5 MCP calls spent of the ~25 soft budget.
- **Gmail / Google-Drive MCP** — not called this run; the digest is
  delivered as the PR itself.

## Tier 1 — fixes applied in this commit

Every finding is a **safe, mechanical, in-repo change** whose fix is
in this branch and whose regression suite passes
(`pytest tests/` → 57/57, `mirror_drift` → 32/32, `night_maintenance
--dry-mode` → exit 0).

### T1-a `README.md`: front-page status is two months stale

`📣 Status — October 2026` on the hero banner (`README.md:46`).
Today is 2026-12-10. Bumped to `📣 Status — December 2026`. News
copy left as-is (all still describes past-tense "landed" items that
remain true today).

### T1-b `architectures.py` docstring: enumeration + date, 8 new archs missing

Both mirrored copies of `architectures.py` (`comfyui-spellcaster/` and
`plugins/gimp/comfyui-connector/`) carried the module-level
`SUPPORTED ARCHITECTURES (as of October 2026):` block at line 21,
listing **21 fully-registered archs** while the registry on disk now
holds **29 fully-registered + 6 stubs = 35 `_reg()` entries**. The
delta (eight new archs, all merged after the 2026-10-16 digest) was
**not** listed anywhere in the docstring — a fresh reader looking
for the supported set would miss them.

Bumped the header to `(as of December 2026):` and expanded each
section:

- **Image** — added `flux2dev`, `flux3klein`, `krea2`, `qwen_image`
  with one-line shape notes (loader / steps / CLIP mode).
- **Video** — added `skyreels`, `longcat`, `minimax_h3`.
- **Other** — added `aurasr` (AuraSR v2 GAN upscaler).

Also tightened the `ltx:` note from "LTX video" to "LTX video 2.x"
(the registered defaults now target 2.3+). Stub list unchanged.

Mirror drift: identical edit applied to both copies,
`python tests/mirror_drift.py` → `OK: 32/32  DRIFT: 0`.

### T1-c `tools/upgrade_research.py`: HF arch-query map missing 8 archs

`_HF_ARCH_QUERIES` had entries for 27 archs but the registry on disk
has 35. That means `_hf_query_for_method(build_<arch>_*)` returned
`None` for 8 fully-registered archs, so a live `huggingface` or
`civitai` backend run would **silently skip** candidate research for
them — exactly the same bug class the 2026-10-16 digest fixed for
11 other archs.

Added mappings for: `flux2dev`, `flux3klein`, `krea2`, `qwen_image`,
`skyreels`, `longcat`, `minimax_h3`, `aurasr`. Also broadened the
existing `ltx` entry to put `"ltx-2.5"` / `"ltx-2.3"` ahead of the
older `"ltx-video"` / `"ltx-2"` (the current fleet target is 2.5).

Also bumped the stale method-count claim in the module docstring from
"`build_*` methods — 70 at the time of that pass, 75 as of
2026-10-16" → "70 at the time of that pass, 78 as of 2026-12-10"
(the tool itself reports `Methods in scope: 78` on the current tree).

### T1-d `tools/upgrade_research.py`: bare `"flux"` term in `flux1dev` greedily matched every `flux*` method (pre-existing bug)

Discovered while verifying T1-c that **every** flux-family method
was routing to `flux1dev`'s terms, not its own:

```
build_flux2klein_txt2img  → ('flux1dev', ['flux.1-dev', 'flux-1-dev', 'flux'])
build_flux2dev_txt2img    → ('flux1dev', ...)
build_flux3klein_txt2img  → ('flux1dev', ...)
build_flux_kontext_img2img→ ('flux1dev', ...)
```

Root cause: `_HF_ARCH_QUERIES["flux1dev"]` had `"flux"` as a bare
third term. `_hf_query_for_method` iterates the dict in insertion
order and returns the first substring match — so the bare `"flux"`
in `flux1dev`'s list hit **before** more specific arch keys like
`flux2klein`, `flux2dev`, `flux3klein` could ever match. The HF
query for a `build_flux2dev_*` method was therefore running against
`["flux.1-dev", "flux-1-dev", "flux"]` instead of the correct
Flux-2-Dev search terms, so **zero** Flux-2-Dev results would ever
come back.

Tightened `flux1dev`'s terms to `["flux.1-dev", "flux-1-dev"]`
(dropped the bare `"flux"`). Verified routing after the fix:

```
build_flux1dev_txt2img    → ('flux1dev',    ['flux.1-dev', 'flux-1-dev'])
build_flux2klein_txt2img  → ('flux2klein',  ['flux.2-klein', 'flux2-klein'])
build_flux_kontext_img2img→ ('flux_kontext',['flux-kontext', 'flux.1-kontext'])
build_flux2dev_txt2img    → ('flux2dev',    ['flux.2-dev', 'flux2-dev'])
build_flux3klein_txt2img  → ('flux3klein',  ['flux-3-image-klein', ...])
```

Downgraded from a Tier-2 "pending operator call" to Tier-1 ship-now
because:

- The function's contract is "arch-id substring", and `"flux"` was
  never a legitimate arch id — it's always been wrong.
- No other arch entry has a bare generic term that similarly swallows
  a family (`"wan"` is also short but doesn't collide; `"flux"` is
  uniquely bad because 5+ flux archs exist).
- Zero call sites expected the old behavior (the old behavior
  returned the wrong arch, so any downstream code that compared
  arch_id was silently working against `flux1dev`).

**Verification of T1-a through T1-d**

- `pytest tests/` — `57 passed in 6.84s`.
- `python tools/upgrade_research.py --dry-run` — exit `0`, same shape
  as before (`4 proposals from 5 backends`, `Methods in scope: 78`).
- `python tests/mirror_drift.py` — `OK: 32/32   DRIFT: 0`.
- `python tests/night_maintenance.py --dry-mode --quiet` — exit `0`.

## Tier 2 — model-integration candidates (need human VRAM/quality/risk call)

Sourced via Hugging-Face MCP (`hf_fs ls hf://models/trending`,
`search`, `hub_repo_details`). All numbers are the HF report at the
time of this digest.

| Model | Date | Replaces / adds | VRAM (fp16) | Risk | Tier | Integration notes |
|-------|------|-----------------|-------------|------|------|-------------------|
| **Comfy-Org/MiniMax-H3-Image** | 2026-12-09 | NEW image-domain companion to the already-registered `minimax_h3` **video** arch | ~10 GB (shared MiniMax CLIP+VAE as the video arch) | medium | 2 | 561 likes / 7.1M downloads. `diffusion-single-file` → drops into `ComfyUI/models/checkpoints/`. The `minimax_h3` arch currently registered at `architectures.py:1336` is video-only (`supported_methods=("video_gen", "video_img2video")`) — this image variant would need either a sibling `_reg("minimax_h3_image", ...)` entry or an extension of the existing one. 12 HF spaces live-demoing it, so the community adoption is real. |
| **Comfy-Org/MOSS-Image** | 2026-11-04 | NEW image arch — Apache-2.0 | ~10 GB | medium | 2 | 756 likes / 10.8M downloads — among the highest-trafficked diffusion-single-file images on HF. Apache-2.0 (licence-clean for shipping). 20+ demo spaces. Would land as a NEW `_reg("moss_image", ...)` entry; shape is ComfyUI's single-file loader so should slot beside Flux-2-Klein's registration. |
| **Comfy-Org/Ming-Image** | 2026-12-02 | NEW design-focused image arch (MIT) | ~10 GB | medium | 2 | 129 likes / 712K downloads. MIT. Base model `inclusionAI/Ming-Image-0.1-Design` — tuned for graphic-design output (logos, posters). 15+ demo spaces. Would be a `_reg("ming_image", ...)` entry; design-specialist niche is complementary, not a replacement for anything registered. |
| **Comfy-Org/UltraTex** | 2026-11-23 | Text-rendering fine-tune on top of FLUX.2-klein-9B | ~11 GB (fp8 variants available) | low | 2 | 34 likes / 216K downloads. **Base model is `black-forest-labs/FLUX.2-klein-9B`** — same shape as the already-registered `flux2klein` arch. Could ship as a LoRA/variant option on `flux2klein` rather than a new arch. Worth it if the operator wants a text-in-image lane; otherwise skip. |
| **Comfy-Org/RelayVSR** | 2026-11-11 | NEW video super-resolution — pairs with existing image upscalers (`supir`, `aurasr`) | ~4 GB | low | 2 | 231 likes / 683.9K downloads. Apache-2.0. Base `kopper/RelayVSR`. Spellcaster currently has image upscalers (`supir`, `aurasr`) but no dedicated video upscaler path — the LTX-2.5 IC-LoRA-Pixel-Spatial-Upscaler covers video-domain upscale but only via LTX. RelayVSR would be arch-agnostic for video. |
| **Comfy-Org/BiRefNet-v2** | 2026-12-09 | Better mask-generation than SAM3 for salient/background segmentation | ~1 GB | low | 2 | 31 likes / 8.0K downloads (fresh, 1 day old). `base_model: ZhengPeng7/BiRefNet-V2-COD` — the COD variant is tuned for camouflaged/background removal, complementary to SAM3's point/text-prompted segmentation. Would wire into GIMP's "remove background" verb. |
| **Comfy-Org/marigold-v2-0** | 2026-11-22 | Depth-estimation upgrade for ControlNet depth-guided generation | ~2 GB | low | 2 | 64 likes / 228K downloads. Apache-2.0. Base `huawei-bayerlab/marigold-v2-0`. If spellcaster's ControlNet depth lane is currently using a SAM2/MiDaS-shape depth map, swapping to Marigold v2 is a quality bump. |
| **Comfy-Org/Pixal3D** | 2026-11-29 | Image-to-3D comparator for `hunyuan_3d` | ~6 GB | medium | 2 | 153 likes / 3.3M downloads — much higher traction than `Comfy-Org/Direct3D-v3` (13 likes). TencentARC lineage, MIT license. Direct comparator to Hunyuan3D 2.x for mesh-generation quality; worth a benchmark before committing fleet storage. |
| **Comfy-Org/Direct3D-v3** | 2026-12-07 | Alternate image-to-3D | ~5 GB | medium | 2 | 13 likes / 3.1K downloads (fresh). MIT. Base `wushuang98/Direct3D-V3`. Lower-traction alternative to Pixal3D above; include for completeness but Pixal3D is the better default bet. |
| **Comfy-Org/SenseNova-U1** | 2026-11-24 | Multi-modal (any-to-any) model | ~10 GB | high | 2 | 57 likes / 234K downloads. Apache-2.0. Unified image-generation + image-editing + chat-conditioning. Interesting but `any-to-any` doesn't cleanly map onto spellcaster's `_reg()` shape (which assumes task-per-arch). Defer until there's an obvious use case. |
| **Comfy-Org/PAN2** | 2026-12-10 | NEW text-to-video (very fresh) | ~8 GB | medium | 2 | 55 likes / 67.7K downloads. Apache-2.0. Base `IFM/PAN2`. Fresh today — not enough adoption signal yet to justify a fleet download over LTX-2.5 or Wan-2.2; park for a future digest. |
| **ideogram-ai/Ideogram-4.6-dev** | 2026-12-09 | NEW image-to-image model from a major commercial vendor | ~18 GB fp16 (9.3B params) | medium | 2 | 546 likes / 1.5K downloads (fresh, gated). First Ideogram weights on HF. `license: other` + gated=auto → needs HF login + licence review before fleet download. `diffusers:Ideogram46Pipeline` — not single-file ComfyUI, so ships as a diffusers-pipeline integration (more plumbing than typical). High name recognition; worth the licence read. |
| **GensPI/Vidu-S3** | 2026-12-10 | NEW real-time avatar / audio-to-video | unknown — library `vidu-s3` is custom | high | 2 | 501 likes / 0 downloads (fresh today). Tagged `real-time`, `avatar`, `audio-to-video`, `video-to-video`. Custom library (not diffusers, not ComfyUI single-file), so would need either a bespoke runner or a custom ComfyUI node pack before integration — significant plumbing cost. Park unless the operator specifically wants real-time avatars. |
| **Tongyi-MAI/Z-Image (non-Turbo)** | 2026-01-28 (base) | Full-quality companion to the already-registered `zit` Z-Image-Turbo arch | ~6 GB | low | 2 | 1,298 likes / 54.3K downloads on base; 5,381 likes / 856K on Turbo. Would pair with existing `zit` as a "quality lane" (standard sampling vs 4-step distill). Simple arch_variant switch rather than a new `_reg()`. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render** | 2026-11-26 | Camera-control / layout-conditioned video adapter | ~2 GB (adapter) | low | 2 | 211 likes / 51.7K downloads. Lightricks-published, same licence contract as the LTX-2.5 base. Would land as `build_ltx_layout_to_render_video`. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Colorization** | 2026-11-26 | B&W → colour video adapter | ~2 GB (adapter) | low | 2 | 23 likes / 164.5K downloads — adoption is on the downloads side, not likes. Gated=auto. Would land as `build_ltx_colorize_video`. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Restore** | 2026-11-26 | Video restoration adapter (pairs with SeedVR / RelayVSR) | ~2 GB (adapter) | low | 2 | 102 likes / 10.6K downloads. Complements existing `seedvr` for a two-stage "restore then super-res" video pipeline. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Day-To-Night / SDR-To-HDR / Water-Simulation / Clean-Plate** | 2026-11-26 | Four small style/effect adapters | ~2 GB each | low | 2 | 23–78 likes each / 10–20K downloads each. Each opens a specialist `build_ltx_*_video` method. Low priority — bundle them in one PR after the LTX-2.5 base lands on the fleet. |
| **Qwen/Qwen4-35B-A3B** | 2026-12-08 | Top-of-chart LLM — candidate for `llm_delegate.py` prompt enhancement upgrade | ~22 GB (A3B active, quantizable) | low | 2 | 7,837 likes / 214K downloads on base; 22M downloads on `unsloth/Qwen4-35B-A3B-GGUF`. Active-params shape (35B total, 3B active) is friendly to LM Studio's prompt-enhancer lane that the 2026-10-16 digest surfaced the `BennyDaBall/Qwen3-4b-Z-Image-Engineer-V4` for. Would be the new default for `llm_delegate`'s "smart assistant" tier. |
| **Comfy-Org/Qwen3.5** | 2026-11-10 | ComfyUI-packaged prompt-helper LLM | ~5 GB | low | 2 | 71 likes / 737K downloads. ComfyUI-single-file packaging, so drops into the Comfy prompt-enhancement node without a diffusers wrapper. Lighter companion to Qwen4-35B. |

### Tier-2 non-model finding

- **MiniMax-H3 arch split (image vs video).** The currently-registered
  `minimax_h3` arch is video-only. `Comfy-Org/MiniMax-H3-Image` has
  7.1M downloads and is image-domain. Decision for the operator: is
  the image-domain variant a sibling `_reg("minimax_h3_image", ...)`
  entry or a method-set expansion (add `IMAGE_METHODS` to the
  existing `supported_methods=("video_gen", "video_img2video")`)?
  Both are structurally reasonable; separate `_reg()` keeps the LoRA
  prefix / CLIP mode cleaner since the image and video shapes are
  likely to diverge.

- **Qwen-Image 2.1 dedup, revisited.** The 2026-10-16 digest surfaced
  four Qwen-Image candidates. One of them — `qwen_image` — has now
  **landed** as a `_reg()` entry. The remaining question (Turbo vs
  base, GGUF vs safetensors) is still a fleet-download decision and
  stays in the local-action queue.

## Tier 3 — local action queue (fleet-only, sandbox can't reach)

Carries over the still-open 2026-10-16 entries that have not been
reported as actioned, plus this run's new ones. A local Hermes /
operator process consumes this block mechanically.

```yaml
local_action_queue:
  # ─── New in 2026-12-10 ────────────────────────────────────────────

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/MOSS-Image
    target_host: spark1
    reason: "756 likes / 10.8M downloads — highest-traffic image-generation arch on HF right now. Apache-2.0 (no licence friction). Would land as _reg('moss_image', ...). diffusion-single-file packaging drops straight into ComfyUI/models/checkpoints/."
    command_hint: "huggingface-cli download Comfy-Org/MOSS-Image --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\moss-image"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/MiniMax-H3-Image
    target_host: spark1
    reason: "Image-domain companion to the already-registered minimax_h3 video arch. 7.1M downloads. Same MiniMax CLIP+VAE as the video arch, so the fleet pays for the text encoder once."
    command_hint: "huggingface-cli download Comfy-Org/MiniMax-H3-Image --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\minimax-h3-image"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/RelayVSR
    target_host: spark2
    reason: "Video super-resolution — spellcaster currently has image upscalers (supir, aurasr) but no arch-agnostic video upscaler. Apache-2.0. ~4 GB."
    command_hint: "huggingface-cli download Comfy-Org/RelayVSR --local-dir D:\\LLM\\ComfyUI\\models\\upscale_models\\relayvsr"
    risk: low

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/marigold-v2-0
    target_host: spark2
    reason: "Depth estimation for ControlNet depth-guided generation. ~2 GB. Apache-2.0. Pair with the existing ControlNet depth lane on sdxl / illustrious / flux1dev archs for a quality bump."
    command_hint: "huggingface-cli download Comfy-Org/marigold-v2-0 --local-dir D:\\LLM\\ComfyUI\\models\\depth\\marigold-v2"
    risk: low

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/BiRefNet-v2
    target_host: spark2
    reason: "Mask-generation (COD variant, tuned for background removal). Complements SAM3's point-prompted segmentation. Would wire into GIMP's remove-background verb. ~1 GB."
    command_hint: "huggingface-cli download Comfy-Org/BiRefNet-v2 --local-dir D:\\LLM\\ComfyUI\\models\\segment\\birefnet-v2"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render
    target_host: spark1
    reason: "Camera-control / layout-conditioning adapter on LTX-2.5. 211 likes / 51.7K downloads. Depends on LTX-2.5 base (previous digest's Tier-3 download). Would land as build_ltx_layout_to_render_video. ~2 GB."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Layout-To-Render"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Restore
    target_host: spark1
    reason: "LTX-2.5 restoration adapter. Pairs with SeedVR + RelayVSR for a two-stage video restore → upscale pipeline."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Restore --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Restore"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Colorization
    target_host: spark1
    reason: "LTX-2.5 B&W → colour video adapter. Gated=auto. 164K downloads despite only 23 likes — download traffic is the real signal."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Colorization --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Colorization"
    risk: low

  - action: download_and_evaluate_llm
    target_repo: unsloth/Qwen4-35B-A3B-GGUF
    target_host: theo
    reason: "22M downloads on GGUF — dominant open LLM. Active-params shape (35B total / 3B active) is friendly to LM Studio's prompt-enhancer lane for llm_delegate.py. Candidate successor to the current LM Studio default."
    command_hint: "huggingface-cli download unsloth/Qwen4-35B-A3B-GGUF --include '*Q4_K_M*' --local-dir D:\\LLM\\LM-Studio\\Qwen4-35B-A3B-GGUF"
    risk: low

  # ─── Carried over from 2026-10-16 (still open, re-filing) ─────────

  - action: download_and_evaluate_model
    target_repo: black-forest-labs/flux-3-image-klein-comfy
    target_host: spark1
    reason: "The flux3klein _reg() entry has now landed in architectures.py:813 (this is what triggered T1-b/T1-c in this digest). Downloading the matching weights unblocks the first real test of the arch. Gated=auto on HF — needs huggingface-cli login on the fleet host once."
    command_hint: "huggingface-cli login  # once\nhuggingface-cli download black-forest-labs/flux-3-image-klein-comfy --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\flux-3-image-klein"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Qwen/Qwen-Image-2.1-Turbo
    target_host: spark2
    reason: "qwen_image _reg() entry has now landed. Prefer the GGUF path (unsloth/Qwen-Image-2.1-Turbo-GGUF, 2.5M downloads) for the 12-GB tier."
    command_hint: "huggingface-cli download unsloth/Qwen-Image-2.1-Turbo-GGUF --include '*Q4_K_M*' --local-dir D:\\LLM\\ComfyUI\\models\\unet\\Qwen-Image-2.1-Turbo-GGUF"
    risk: low

  - action: download_and_evaluate_model
    target_repo: Lightricks/LTX-2.5
    target_host: unknown
    reason: "Still the direct upgrade path for _reg('ltx', ...). HF now shows 15,061 likes / 3.1M downloads on the base repo — dominant open-source i2v. Gated=auto; needs HF login the sandbox doesn't have. ALL the LTX-2.5 IC-LoRA downloads above depend on this base."
    command_hint: "huggingface-cli login  # once, then:\nhuggingface-cli download Lightricks/LTX-2.5 --local-dir D:\\LLM\\ComfyUI\\models\\ltx\\LTX-2.5"
    risk: medium

  - action: audit_sam3_version_on_fleet
    target_repo: facebook/sam3
    target_host: unknown
    reason: "build_sam3_segment uses the SAM3Segment ComfyUI node — this audit confirms which SAM3 weights that node is actually loading (3.0 vs 3.1 vs still-on-sam2). Still unactioned from 2026-10-16."
    command_hint: "powershell -c \"Get-ChildItem D:\\LLM\\ComfyUI\\models -Recurse -Filter 'sam3*' | Select-Object FullName,Length\""
    risk: low

  - action: download_and_evaluate_controlnet
    target_repo: alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1
    target_host: spark2
    reason: "Enables build_controlnet_gen on the zit arch (currently an empty cn list). 480 likes / 136K downloads."
    command_hint: "huggingface-cli download alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1 --local-dir D:\\LLM\\ComfyUI\\models\\controlnet\\Z-Image-Turbo-Fun-Union-2.1"
    risk: low

  - action: rerun_upgrade_research_from_lan
    target_repo: null
    target_host: unknown
    reason: "Cloud sandbox egress proxy still denies HF + civitai direct CONNECT (403). T1-c + T1-d in this digest expand AND correct the HF arch-query map (eight new arches + the flux1dev substring bug), so a LAN rerun will surface strictly more and more-correct candidates than before."
    command_hint: "python tools/upgrade_research.py --backends huggingface,civitai,comfy_manager,local_index"
    risk: low

  - action: audit_retirable_weights
    target_repo: null
    target_host: unknown
    reason: "If LTX-2.5 replaces LTXV-2.3 and Flux-3-Klein replaces Flux-2-Klein, the older weights on D:\\LLM should be flagged for retirement. tools/audit_disk_vs_registry.py still does not exist (see follow-up #1 below)."
    command_hint: "python tools/audit_disk_vs_registry.py  # tool does not yet exist; a drafting candidate for a future digest's Tier-1."
    risk: low
```

## Follow-ups filed as future Tier-1 candidates

Items observed but not fixed in this run — scope-larger-than-safe or
needing the operator's read first.

1. **`tools/audit_disk_vs_registry.py` still doesn't exist.** Named
   in Tier-3 queues since at least 2026-09-22 but has never been
   written. With four new image archs + three new video archs + one
   new super-res arch landed since October, the retirable-weights
   question is more pressing than before. Writing it is a ~100-line
   Tier-1 candidate for a future digest: read `architectures.py` +
   walk `ComfyUI/models/*`, print paths matching `registered=True`
   arches that have more than one weights candidate on disk. Explicitly
   deferred because I can't test it from the cloud (no `D:\\LLM`
   access).

2. **Transport fallback for `tools/upgrade_research.py`.** Still the
   same gap the 2026-09-22 and 2026-10-16 digests flagged — the
   tool's HF and civitai backends use `urllib`, which the cloud proxy
   403s. Teaching the `huggingface` backend to prefer an MCP
   transport when one is available would let *this* routine run the
   ranked backend from the cloud instead of the skeleton one.
   Doable but it broadens the tool's dependency surface; not shipped
   here.

3. **MiniMax-H3 image-vs-video arch split.** See the Tier-2
   non-model finding above. When the operator decides, it's a
   one-line choice between a sibling `_reg()` entry or a
   `supported_methods` extension on the existing one.

4. **Hunyuan3D 2.1 vs Pixal3D decision.** Pixal3D now has 3.3M
   downloads / 153 likes while Hunyuan3D 2.1 was the planned upgrade
   in the 2026-10-16 digest. The fleet-storage choice between the
   two should land before either download happens; otherwise both
   get downloaded and one gets retired a week later.

5. **`_HF_ARCH_QUERIES` match specificity.** T1-d patched one bug
   (bare `"flux"` term) but the underlying heuristic still relies on
   dict insertion order + first-substring match. A future refactor
   could score matches by specificity (longest-match-wins) to make
   this robust against future "short generic prefix" additions. Not
   shipped because no other entries currently collide.

---

_This digest was produced automatically by the `Ecosystem Research
Digest` scheduled task. Sources: HF MCP `hf_fs`, `search`,
`hub_repo_details`; local `tools/upgrade_research.py --dry-run`; AST
scan of `architectures.py`; `pytest tests/`; `tests/mirror_drift.py`;
`tests/night_maintenance.py`._
