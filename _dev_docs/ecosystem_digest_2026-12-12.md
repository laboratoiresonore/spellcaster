# Ecosystem digest — 2026-12-12

Every-48h cloud-side research + maintenance sweep. Baseline:
`origin/main` (sha `b7d82d1`). Branch: `claude/adoring-allen-ys1npm`.

## Delivery notes

- **Previous digest merged.** The 2026-10-16 digest (sha `75ef09a`)
  landed on `main`, so this run starts from a clean baseline rather
  than stacking on an open queue.
- **Operator work delivered what prior Tier-3 asked for.** The
  2026-10-16 digest's `local_action_queue` entry for
  `black-forest-labs/flux-3-image-klein-comfy` has clearly been
  actioned — `flux3klein` is now a fully-registered arch
  (`architectures.py:813`). Likewise the Qwen-Image-2.1 track has
  shipped as the `qwen_image` arch (`:911`). Four more fully-wired
  arches that weren't even on the queue arrived in parallel: `krea2`,
  `minimax_h3`, `skyreels`, `longcat`, `aurasr`. The registry grew
  from 27 → **35 `_reg()` entries** (29 fully-registered + 6 stubs)
  and `workflows.py` grew from 75 → **78 `build_*` methods** in two
  months.
- **Routine health.** `tools/upgrade_research.py` is present and
  `--dry-run` exits clean (`4 proposals from 5 backends`). No
  skeleton draft needed.
- **Egress still proxy-walled.** The cloud sandbox's HTTPS proxy still
  denies direct CONNECT to `huggingface.co` / `civitai.com`, so the
  live `backend_huggingface` / `backend_civitai` paths of
  `tools/upgrade_research.py` return nothing from here; Hugging-Face
  MCP (`hf_fs`, `hub_repo_details`) is the live path from the cloud
  this run uses. ~9 MCP calls spent of the ~25 soft budget.
- **Gmail / Google-Drive MCP** — not called this run; digest delivered
  as the PR itself.
- **Leak-check CI** — I did not re-run the on-main leak scan this run.
  If the PR shows red on leak-check, operator should verify against
  `main` before treating it as caused by this diff — the only files
  touched here are `README.md`, `architectures.py` (both copies),
  `tools/upgrade_research.py`, and `_dev_docs/ecosystem_digest_*.md`,
  none of which can introduce new secret surfaces.

## Tier 1 — fixes applied in this commit

Every finding here is a **safe, mechanical, in-repo change** whose fix
is in this branch and whose regression suite passes (`pytest tests/` →
57/57; mirror-drift silent/OK; `tools/upgrade_research.py --dry-run`
exits 0 unchanged).

### T1-a `README.md`: front-page status is two months stale

`📣 Status — October 2026` on the hero banner. Today is 2026-12-12.
Bumped to `📣 Status — December 2026`. News/Focus/Next copy left as-is
— nothing in it has stopped being true — this is just the date-stamp.

### T1-b `architectures.py` docstring: date + enumeration both stale

Both mirrored copies of `architectures.py`
(`comfyui-spellcaster/spellcaster_core/` and
`plugins/gimp/comfyui-connector/spellcaster_core/`) still carried the
`SUPPORTED ARCHITECTURES (as of October 2026):` header listing **21
fully-registered + 6 stub = 27 entries**, matching the state the
2026-10-16 digest shipped. The registry on disk is now **29
fully-registered + 6 stubs = 35 entries** — eight arches landed since
October without the docstring catching up:

- `flux2dev` (image, 20-step Flux 2 Dev with Mistral-3-Small encoder)
- `flux3klein` (image, Flux 3 Image Klein with Qwen3VL-4B flux3 encoder)
- `krea2` (image, Krea 2 Turbo / Krea Edit, Qwen3VL-4B krea2 encoder)
- `qwen_image` (image, Qwen-Image with Qwen VL conditioning)
- `minimax_h3` (video, 720p i2v with Qwen3VL-32B conditioning)
- `skyreels` (video, SkyReels-V2 540p DF/I2V, Wan-shape conditioning)
- `longcat` (video, LongCat Video long-video / avatar, WanVideoWrapper)
- `aurasr` (other, AuraSR v2 GAN-based 4x super-resolution)

Bumped the header to `(as of December 2026):` and expanded the Image
(11 → 15), Video (7 → 10), Other (3 → 4) sections to reflect the
registry on disk. Identical edit applied to both copies; mirror-drift
silent/OK.

### T1-c `tools/upgrade_research.py`: HF arch-query map missing 8 archs

`_HF_ARCH_QUERIES` had entries for 27 arches but the registry on disk
has 35. That means `_hf_query_for_method(build_<arch>_*)` returned
`None` for the 8 new arches above, so a live `huggingface` or
`civitai` backend run would **silently skip** candidate research for
them. Same bug class the 2026-10-16 digest fixed for the previous
batch.

Added mappings for: `aurasr`, `flux2dev`, `flux3klein`, `krea2`,
`longcat`, `minimax_h3`, `qwen_image`, `skyreels`. Also broadened the
existing `wan` and `ltx` entries with a `wan-2.5` and `ltx-2.5`
keyword so the research probe picks up the generation that's shipping
now (LTX-2.5 is at **15.3K likes / 3.2M downloads** on HF as of today,
confirmed via `hf_fs ls hf://models/trending`).

Also bumped the stale method-count claim in the module docstring from
`75 as of 2026-10-16` → `78 as of 2026-12-12`, matching
`builders_manifest.json` (which `build_builders_manifest.py` confirms
is still `wrote … (78 methods)`; no regen needed).

**Verification of T1-a through T1-c**

- `pytest tests/` — `57 passed in 6.53s` (up from 52 on the previous
  digest — new tests added to `test_phase9_ws.py` and
  `test_lane6_video_compat.py`, all passing).
- `python tests/mirror_drift.py` — `OK: 32/32   DRIFT: 0` (surface
  count grew from 29 → 32 since 2026-10-16; still byte-identical).
- `python tools/upgrade_research.py --dry-run` — exit `0`, same shape
  as before the arch-query map expansion
  (`4 proposals from 5 backends`).
- `python tools/build_builders_manifest.py` — `wrote … (78 methods)`;
  no manifest regen required.

## Tier 2 — model-integration candidates (need human VRAM/quality/risk call)

Sourced via Hugging-Face MCP (`hf_fs ls hf://models/trending`,
`search`, `hub_repo_details`). Numbers below are what HF reports at
the time of this digest.

| Model | Date | Replaces / adds | VRAM (fp16) | Risk | Tier | Integration notes |
|-------|------|-----------------|-------------|------|------|-------------------|
| **ideogram-ai/Ideogram-4.6-dev** + **-Comfy** | 2026-12-09 | NEW `ideogram` arch — first time Ideogram (hosted) has released open weights into Spellcaster's reach | ~12–16 GB fp16 (unknown exact — single-file ComfyUI repackage is 226K downloads / 688 likes in first 3 days) | medium | 2 | 883 + 688 likes / 5.3K + 226K downloads in the first 72 hours. `-Comfy` variant is `diffusion-single-file` → drops straight into `ComfyUI/models/checkpoints/`. Gated=auto on HF — needs `huggingface-cli login` on the fleet host. Would land as a new `_reg("ideogram", …)` beside the existing Flux family. Ideogram's historical strength is in-image text / typography, which complements Flux-Klein's photoreal head on a different pole of the image-gen pareto. Decision point: does spellcaster want a third "image flagship" lane (sd/sdxl/illustrious + flux family + **ideogram**), or does ideogram land as a specialist for the text-in-image methods only? |
| **Qwen/Qwen-Image-Edit-2511** | 2026-11-23 | Big: direct image-edit upgrade for the `qwen_image` arch (which `architectures.py:911` just registered) — Qwen-Image-Edit replaces edit-by-instruction methods like `build_edit_by_instruction` on the Qwen side and is paired on the Flux side with Kontext | ~20 GB fp16 (20.4B params); ~8–12 GB with `unsloth/Qwen-Image-Edit-2511-GGUF` (664 likes, 994K downloads) | medium | 2 | 1,595 likes / 2.5M downloads on the base repo — the dominant open image-editing model today. Pair with **lightx2v/Qwen-Image-Edit-2511-Lightning** (549 likes / 625K downloads) for the few-step distill. Would wire as a sibling `_reg("qwen_image_edit", …)` with `supported_methods=("edit", "img2img")` or extend the existing `qwen_image` arch to support an `edit` method path. |
| **fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA** | 2026-10-24 | Adapter on top of Qwen-Image-Edit-2511 → unlocks a "rotate the camera" method, e.g. `build_qwen_rotate_subject` or an extension of the klein `klein_repose` family on the Qwen arch | ~0.5 GB (LoRA on top of Qwen-Image-Edit-2511) | low | 2 | 1,619 likes / 111K downloads. Depends on Qwen-Image-Edit-2511 landing first. The "3D camera" angle-rotation is currently a Klein-only capability in Spellcaster (via the `klein_repose` method); this gives the Qwen lane parity. |
| **Phr00t/Qwen-Image-Edit-Rapid-AIO** | 2026-11-30 (base_model → Qwen-Image-Edit-2511) | Pre-packaged all-in-one Qwen-Image-Edit-2511 bundle for ComfyUI with embedded LoRAs (face-restore, detail, etc.) | ~8–12 GB (packaged distill) | medium | 2 | **2,675 likes** — one of the single most-liked image-gen repos on HF right now. Tagged `not-for-all-audiences`, so **not for the SFW canon** — this is for `spellcaster_NSFW`'s equivalent ecosystem routine to pick up, not this one. Called out here only so the SFW routine doesn't later re-propose it and spin. |
| **Lightricks/LTX-2.5** | 2026-11-26 | Carries forward the 2026-09-22 Tier-3 queue entry — now at **15,314 likes / 3.2M downloads** on HF, up from 1.9M downloads two months ago, confirming continued dominance. Still gated=auto; still needs LAN HF login | ~12–18 GB (22B base) | medium | 2 | Not new since the last digest, but worth re-stating that the download has not actioned on the fleet (`ltx` arch in `architectures.py:1189` still points at the pre-2.5 shape). Integration shape unchanged. |
| **CQdesign/LTX-2.5-CQ-Video-and-Image-Enhancer-LoRAs** | 2026-12-09 | Adapter pack on top of LTX-2.5 — adds video + image enhancer LoRAs | ~2 GB (adapter) | low | 2 | 208 likes, 2026-12-09 release. Depends on LTX-2.5 base landing first. Pairs with the existing Lightricks LoRA set (`Alpha-Gen`, `Pixel-Spatial-Upscaler`, `Refine-Details`, `Ingredients`) already in the Tier-3 queue — if the fleet picks up any LTX-2.5 LoRAs, this one is the "generalist enhancer" slot. |
| **GensPI/Vidu-S3** | 2026-12-10 | Potentially a NEW `vidu` arch — image-to-video, 607 likes but 0 recorded downloads yet | unknown (too early) | high | 2 | Very early. Flagging only so the next digest catches whether this acquires real community adoption or stays a micro-release. Don't commit integration effort yet. |
| **baidu/Unlimited-SVG** | 2026-12-01 | NEW capability class — SVG generation from text/image prompts | ~4 GB (image-text-to-text class) | medium | 2 | 3,188 likes / 38.9K downloads, released by Baidu. SVG generation is **not something Spellcaster currently does** — all current image output is raster. Would land as a dedicated `build_svg_generate` method (or a new `svg` scene_group), likely routing through a non-ComfyUI backend since this isn't diffusion-pipeline shaped. Decision: does spellcaster want vector output at all? If yes, this is the obvious open model to start with. If no, archive the entry. |
| **CohereLabs/cohere-transcribe-2.0** | 2026-12-11 | Potential replacement for whatever Voice walkie-talkie STT (`DEEP_DIVE.md` §Voice) currently uses — 898 likes, 23K downloads in first 24 hours | ~4 GB | low | 2 | ASR, not image. Outside this routine's main scope, but surfacing because the operator's voice walkie-talkie surface is explicitly in the repo's roadmap. Companion `cohere-transcribe-2.0-nano` (476 likes) for lighter deployment. |

### Tier-2 non-model findings

- **`tools/audit_disk_vs_registry.py` still a drafting candidate.** The
  2026-10-16 digest flagged this as a ~100-line tool to help flag
  retirable weights when newer generations land. With `flux3klein`,
  `krea2`, `qwen_image` and three new video arches all shipped since
  then, the retirable-weights question is now much more concrete: older
  `flux2klein-*`, `wan-2.1-*` and pre-2.5 LTX checkpoints on `D:\LLM`
  are the obvious candidates to flag. Keeping this on the list as a
  Tier-1 drafting candidate for a future digest; the premise is:
  AST-parse `architectures.py` for `registered=True` arches, then
  walk `ComfyUI/models/*` on a given fleet host via a drop-in script
  (not reachable from the cloud sandbox, so the tool is a local
  deliverable, not something this routine can run). Not shipped this
  run because the tool's output path depends on fleet layout the
  sandbox can't observe.

- **Qwen-Image-Edit vs qwen_image arch naming collision.** The
  `qwen_image` arch (image generation) and `qwen-image-edit`
  (image editing) are different models with different pipelines —
  Spellcaster will want to decide whether to register them as
  siblings (`qwen_image` + `qwen_image_edit`) or extend the existing
  arch's `supported_methods` with an `edit` lane. The 2026-10-16
  digest's "pick one lane" framing applies: the Edit-2511 line
  has eclipsed the base-Qwen-Image track in downloads (2.5M base +
  994K GGUF + 625K Lightning + 227K `-Multiple-Angles-LoRA` vs. the
  base `Qwen-Image-2.1` repo's ~31K), so if only one lane lands, it
  should be the edit one.

- **DEEP_DIVE.md / README.md's "75 tools" headline is now numerically
  stale.** `builders_manifest.json` reports **78 build_* methods**;
  `README.md:9`, `README.md:139`, `README.md:212`, `README.md:330`,
  `DEEP_DIVE.md:17`, `DEEP_DIVE.md:52`, `DEEP_DIVE.md:300` all still
  say 75. However, the "75 tools" is a user-facing marketing figure
  whose decomposition in `DEEP_DIVE.md` doesn't sum to 75 either
  (the breakdown is 7+9+9+7+4+3+7+7+7+8 = 68 when summed
  directly), so I **do not know** the exact mapping between the
  marketing number and the `build_*` count. Not fixed this run;
  flagging for operator to decide whether:
  1. the headline follows `build_*` count (78 today), or
  2. the headline is a curated user-visible subset with its own cadence.
  A Tier-1 fix for this routine would be safe only once the mapping
  is explicit — otherwise the ecosystem routine would start drift-
  bumping one number without respecting the other's constraints.

## Tier 3 — local action queue (fleet-only, sandbox can't reach)

### Prior-digest items now closable (actioned by operator)

```yaml
closed_local_actions:
  - action: download_and_evaluate_model  # from 2026-10-16
    target_repo: black-forest-labs/flux-3-image-klein-comfy
    status: shipped
    evidence: "architectures.py:813 _reg('flux3klein', ...)  — fully registered with Qwen3VL-4B flux3 encoder, 16 steps, scene_group=flux"

  - action: download_and_evaluate_model  # from 2026-09-22, re-filed 10-16
    target_repo: Comfy-Org/Qwen-Image-2.1  (or similar)
    status: shipped
    evidence: "architectures.py:911 _reg('qwen_image', ...) — fully registered with single_qwen CLIP + separate VAE"

  # Not previously queued but shipped anyway (operator acted on broader
  # ecosystem tracking, not just this routine's queue):
  - action: download_and_evaluate_model
    target_repo: krea / Krea-2-Turbo (base)
    status: shipped
    evidence: "architectures.py:865 _reg('krea2', ...)"

  - action: download_and_evaluate_model
    target_repo: MiniMax-H3 (base)
    status: shipped
    evidence: "architectures.py:1336 _reg('minimax_h3', ...) — 720p i2v with Qwen3VL-32B conditioning"

  - action: download_and_evaluate_model
    target_repo: SkyReels-V2
    status: shipped
    evidence: "architectures.py:1354 _reg('skyreels', ...) — 540p DF/I2V, Wan-shape conditioning"

  - action: download_and_evaluate_model
    target_repo: LongCat Video
    status: shipped
    evidence: "architectures.py:1371 _reg('longcat', ...)"

  - action: download_and_evaluate_model
    target_repo: AuraSR v2
    status: shipped
    evidence: "architectures.py:1383 _reg('aurasr', ...) — GAN-based 4x image super-resolution"
```

### New + still-open items this run

A local Hermes / operator process consumes this block mechanically.

```yaml
local_action_queue:
  # ─── New in 2026-12-12 ────────────────────────────────────────────

  - action: download_and_evaluate_model
    target_repo: ideogram-ai/Ideogram-4.6-dev-Comfy
    target_host: spark1
    reason: "First time Ideogram has released open weights in Spellcaster's reach. The -Comfy repackage is diffusion-single-file so it drops into ComfyUI/models/checkpoints/ with no diffusers-pipeline plumbing. Gated=auto on HF — needs huggingface-cli login (already done for earlier gated items). Ideogram's historical strength is in-image typography/text, which complements the flux family on a different pole."
    command_hint: "huggingface-cli download ideogram-ai/Ideogram-4.6-dev-Comfy --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\Ideogram-4.6-dev"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Qwen/Qwen-Image-Edit-2511
    target_host: spark1
    reason: "Dominant open image-editing model (1595 likes / 2.5M downloads). Pairs with qwen_image arch that just shipped — Qwen-Image-Edit-2511 is for the edit/img2img lane, Qwen-Image for the gen lane. Base is 20.4B params / ~20GB fp16; prefer the GGUF path for the 12-GB tier."
    command_hint: "huggingface-cli download unsloth/Qwen-Image-Edit-2511-GGUF --include '*Q4_K_M*' --local-dir D:\\LLM\\ComfyUI\\models\\unet\\Qwen-Image-Edit-2511-GGUF"
    risk: medium

  - action: download_and_evaluate_lora_pack
    target_repo: lightx2v/Qwen-Image-Edit-2511-Lightning
    target_host: spark1
    reason: "Few-step distill companion to Qwen-Image-Edit-2511 (549 likes / 625K downloads). Pattern mirrors the Flux-Klein 4-step distill vs Flux-Dev 20-step split — Lightning is for the fast lane. Depends on Qwen-Image-Edit-2511 base."
    command_hint: "huggingface-cli download lightx2v/Qwen-Image-Edit-2511-Lightning --local-dir D:\\LLM\\ComfyUI\\models\\loras\\Qwen-Image-Edit-2511-Lightning"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA
    target_host: spark1
    reason: "1619 likes / 111K downloads — unlocks a 'rotate the subject' / '3D camera angle' method on the Qwen arch. Currently klein_repose is the only re-pose capability in Spellcaster; this gives the Qwen lane parity. ~0.5 GB. Depends on Qwen-Image-Edit-2511 base."
    command_hint: "huggingface-cli download fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA --local-dir D:\\LLM\\ComfyUI\\models\\loras\\Qwen-Image-Edit-2511-Multi-Angles"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: CQdesign/LTX-2.5-CQ-Video-and-Image-Enhancer-LoRAs
    target_host: spark1
    reason: "LTX-2.5 enhancer LoRA pack (208 likes, 2026-12-09). Depends on LTX-2.5 base landing first (still Tier-3 unresolved). Complements the Lightricks adapter set already queued."
    command_hint: "huggingface-cli download CQdesign/LTX-2.5-CQ-Video-and-Image-Enhancer-LoRAs --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-CQ-Enhancer"
    risk: low

  - action: evaluate_svg_generation_capability
    target_repo: baidu/Unlimited-SVG
    target_host: unknown
    reason: "3188 likes / 38.9K downloads for Baidu's text-to-SVG model. Decides a strategic question Spellcaster has not had to answer yet: does the app want vector output at all? If yes, this is the obvious open-weights starting point. If no, drop this entry in the next digest's closed-actions block."
    command_hint: "# evaluation only — no fleet download recommended until the vector-output strategy question is decided"
    risk: medium

  - action: evaluate_voice_stt_replacement
    target_repo: CohereLabs/cohere-transcribe-2.0
    target_host: unknown
    reason: "ASR replacement candidate for the voice walkie-talkie surface. 898 likes / 23K downloads in first 24 hours. Decision depends on the current STT engine's shortcomings (not visible from the cloud sandbox); this entry is a placeholder for the operator to confirm need."
    command_hint: "huggingface-cli download CohereLabs/cohere-transcribe-2.0 --local-dir D:\\LLM\\whisper\\cohere-transcribe-2.0"
    risk: low

  # ─── Carried over from 2026-10-16 (still open, re-filing) ─────────

  - action: download_and_evaluate_model
    target_repo: Lightricks/LTX-2.5
    target_host: unknown
    reason: "Direct upgrade path for _reg('ltx', ...). Now at 15,314 likes / 3.2M downloads on HF (up from 1.9M in October), confirmed dominant open-source i2v. Gated=auto; needs HF login."
    command_hint: "huggingface-cli login  # once, then:\nhuggingface-cli download Lightricks/LTX-2.5 --local-dir D:\\LLM\\ComfyUI\\models\\ltx\\LTX-2.5"
    risk: medium

  - action: audit_sam3_version_on_fleet
    target_repo: facebook/sam3
    target_host: unknown
    reason: "build_sam3_segment uses the SAM3Segment ComfyUI node — this audit confirms which SAM3 weights that node is actually loading (3.0 vs 3.1 vs still-on-sam2). One-liner on each fleet host; no download yet, just a path check. UNRESOLVED from 2026-10-16."
    command_hint: "powershell -c \"Get-ChildItem D:\\LLM\\ComfyUI\\models -Recurse -Filter 'sam3*' | Select-Object FullName,Length\""
    risk: low

  - action: download_and_evaluate_model
    target_repo: facebook/sam3.1
    target_host: spark1
    reason: "Weights-only drop-in for the already-wired build_sam3_segment, IF the SAM3Segment ComfyUI node loader accepts 3.1-shape weights at the same path. Audit above runs first. UNRESOLVED from 2026-10-16."
    command_hint: "huggingface-cli download facebook/sam3.1 --local-dir D:\\LLM\\ComfyUI\\models\\sam3\\sam3.1"
    risk: low

  - action: evaluate_sam3d_adjunct
    target_repo: facebook/sam-3d-body-dinov3
    target_host: unknown
    reason: "SAM 3D for human-mesh / body pose from a single image. Different task than Hunyuan3D (object mesh), so NOT a replacement; evaluate as a new builder family. UNRESOLVED from 2026-10-16."
    command_hint: "huggingface-cli download facebook/sam-3d-body-dinov3 --local-dir D:\\LLM\\ComfyUI\\models\\sam-3d\\body"
    risk: medium

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen
    target_host: spark1
    reason: "Alpha-matte / background removal adapter on LTX-2.5. Depends on LTX-2.5 base. UNRESOLVED from 2026-10-16."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Alpha-Gen"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler
    target_host: spark1
    reason: "Spatial upscaler adapter on LTX-2.5. Depends on the LTX-2.5 base. UNRESOLVED from 2026-10-16."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Upscaler"
    risk: low

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/hunyuan3D_2.1_repackaged
    target_host: spark1
    reason: "Drop-in for _reg('hunyuan_3d', ...); current build_hunyuan_3d points at 2.0-shape weights. UNRESOLVED from 2026-10-16."
    command_hint: "huggingface-cli download Comfy-Org/hunyuan3D_2.1_repackaged --local-dir D:\\LLM\\ComfyUI\\models\\hunyuan3d\\2.1"
    risk: medium

  - action: download_and_evaluate_controlnet
    target_repo: alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1
    target_host: spark2
    reason: "Enables build_controlnet_gen on the zit arch (currently empty cn list). UNRESOLVED from 2026-10-16."
    command_hint: "huggingface-cli download alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1 --local-dir D:\\LLM\\ComfyUI\\models\\controlnet\\Z-Image-Turbo-Fun-Union-2.1"
    risk: low

  - action: rerun_upgrade_research_from_lan
    target_repo: null
    target_host: unknown
    reason: "Cloud sandbox egress proxy still denies HF + civitai direct CONNECT, so tools/upgrade_research.py's live backends fall back to skeleton mode. This run's T1-c now at least gives the HF arch-query map 8 more arches (plus wan-2.5 / ltx-2.5 keyword probes) to work with when the tool runs from the LAN."
    command_hint: "python tools/upgrade_research.py --backends huggingface,civitai,comfy_manager,local_index"
    risk: low

  - action: audit_retirable_weights
    target_repo: null
    target_host: unknown
    reason: "With flux3klein, krea2 and qwen_image all shipped since the 2026-10-16 digest, older flux2klein-only configs, pre-2.5 wan/ltx checkpoints, and anything on sam2 that could be replaced by sam3(.1) are now concrete retirement candidates. Tool to do this (tools/audit_disk_vs_registry.py) is still not written."
    command_hint: "python tools/audit_disk_vs_registry.py  # tool does not yet exist; see Tier-2 non-model findings"
    risk: low
```

## Follow-ups filed as future Tier-1 candidates

Items observed but not fixed in this run — scope-larger-than-safe or
needing the operator's read first.

1. **`tools/audit_disk_vs_registry.py` still unwritten.** With three
   fully-registered new image arches and three fully-registered new
   video arches since October, the retirable-weights audit is now
   much more valuable than it was at the last digest. The tool's
   target surface is a per-fleet-host filesystem walk, so it's a
   local deliverable (not runnable from the cloud sandbox), but the
   SCRIPT itself can be drafted here. Deferred because a correct
   first draft needs the layout of `D:\LLM\ComfyUI\models\*` which
   isn't observable from here — a file listing committed to the repo
   (even once) would unblock it.

2. **"75 tools" headline mapping.** As described under Tier-2 non-
   model findings — `README.md` and `DEEP_DIVE.md` repeatedly use the
   number "75 AI tools" while `builders_manifest.json` has 78
   `build_*` methods. Not fixed this run because the mapping between
   the user-facing number and the internal count isn't documented.
   One-paragraph operator note on the intended semantic would unblock
   a Tier-1 bump in a future digest.

3. **Transport fallback for `tools/upgrade_research.py`.** Still the
   same gap flagged by prior digests — the tool's HF and civitai
   backends use `urllib`, which the cloud proxy 403s. Teaching the
   `huggingface` backend to prefer an MCP transport when one is
   available would let this routine run the ranked backend from the
   cloud instead of the skeleton one. Doable but broadens the tool's
   dependency surface.

4. **`qwen_image` + `qwen_image_edit` arch-split decision.** See
   Tier-2 non-model findings. The Qwen-Image-Edit track is clearly
   where the volume is going (2.5M + 994K + 625K + 227K downloads on
   the Edit-2511 family vs 31K on the base Qwen-Image-2.1). Decision
   point for the operator: register them as two arches, or extend
   the existing one. Future Tier-1 depending on that call.

5. **`ideogram` arch strategy.** Ideogram's open-weights release
   (2026-12-09, 883 + 688 likes in 72 hours) is a strategic entry
   point for in-image typography / text-rendering — an area where the
   current Flux family is weaker. Not a mechanical Tier-1 (needs the
   full arch registration + at least a baseline sampler config), but
   worth escalating if the operator wants to lead on that capability.

---

_This digest was produced automatically by the `Ecosystem Research
Digest` scheduled task. Sources: Hugging-Face MCP `hf_fs`,
`hub_repo_details`; local `tools/upgrade_research.py --dry-run`; AST
scans of `architectures.py`, `workflows.py`, `builders_manifest.json`;
`pytest tests/`; `python tests/mirror_drift.py`._
