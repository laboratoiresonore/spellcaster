# Ecosystem digest — 2026-12-06

Every-48h cloud-side research + maintenance sweep. Baseline:
`origin/main` (sha `b7d82d1`). Branch: `claude/ecosystem-digest-2026-12-06`.

## Delivery notes

- **Previous digest status.** The 2026-10-16 digest was never
  explicitly reported merged in-session, but `origin/main` at
  `b7d82d1` carries all of its T1 edits (status date → October,
  27-arch docstring block, 11 extra `_HF_ARCH_QUERIES` entries). The
  operator has since shipped **8 more arches** on top of the 2026-10-16
  state — `flux2dev`, `flux3klein`, `krea2`, `qwen_image` at the image
  tier and `minimax_h3`, `skyreels`, `longcat`, `aurasr` on the video /
  other tiers — all fully `registered=True`. This brings the registry
  from 21 fully-registered + 6 stubs = **27** to 29 fully-registered +
  6 stubs = **35 arches** on disk; the `architectures.py` docstring
  lagged that growth by two months, which is this run's largest T1
  fix. The on-disk builder count is now **78** (was 75 at 2026-10-16).
- **Routine health.** `tools/upgrade_research.py --dry-run` executes
  cleanly, same `4 proposals from 5 backends` shape as before.
- **Egress still proxy-walled.** The cloud sandbox HTTPS proxy still
  denies direct CONNECT to `huggingface.co` / `civitai.com`, so the
  live `backend_huggingface` / `backend_civitai` paths of
  `tools/upgrade_research.py` return nothing from here; Hugging-Face
  MCP (`hf_fs ls/search`, `hub_repo_details`) is the live path from
  the cloud this run uses. ~12 MCP calls spent of the ~25 soft budget.
- **Gmail / Google-Drive MCP** — not called this run; the digest is
  delivered as the PR itself.
- **Leak-check CI** — scanning current `main`'s tracked tree with the
  canonical pattern list from `.githooks/leak-patterns`: clean. No
  new offenders in the two-month diff.

## Tier 1 — fixes applied in this commit

Every finding here is a **safe, mechanical, in-repo change** whose fix
is in this branch and whose regression suite passes (`pytest tests/` →
57/57).

### T1-a `README.md`: front-page status is two months stale

`📣 Status — October 2026` on the hero banner. Today is 2026-12-06.
Bumped to `📣 Status — December 2026`. News/Focus/Next copy left
as-is — all still describes past-tense "landed" items that remain true
today (self-healing installer, LM Studio prompt enhancement, mirror
sync, DaVinci Resolve plugin still-in-test). No new big-ticket
November / December item has been operator-called yet, so nothing
belongs in the hero banner that isn't already there.

### T1-b `architectures.py` docstring: 8 new fully-registered arches missing from enumeration

Both copies of `architectures.py`
(`comfyui-spellcaster/spellcaster_core/` and
`plugins/gimp/comfyui-connector/spellcaster_core/`) carried the
`SUPPORTED ARCHITECTURES (as of October 2026):` block listing **21
fully-registered + 6 stubs = 27 arches** — the state after the
2026-10-16 fix. The registry on disk has grown to **29
fully-registered + 6 stubs = 35 arches** since then; the enumeration
is docstring-only (the registry itself remains source-of-truth, no
behavioural change) but a two-month-stale docstring is exactly the
"stale version number in a doc" Tier-1 case the brief calls out.

Expanded the three sections:

- **Image (11 → 15)**: added `flux2dev` (20-step Mistral-3-Small
  flux2 encoder), `flux3klein` (Qwen3VL-4B flux3 encoder, 8-28 steps),
  `krea2` (Qwen3VL-4B krea2 encoder + Qwen Image VAE, 8 steps),
  `qwen_image` (Qwen 2.5 VL 7B + Qwen Image VAE).
- **Video (7 → 10)**: added `minimax_h3` (joint video+audio, NVFP4 on
  Spark2), `skyreels` (SkyReels-V2 1.3B 540p, Wan-compatible
  conditioning + VAE), `longcat` (WanVideoWrapper-based long video /
  avatar extension).
- **Other (3 → 4)**: added `aurasr` (AuraSR v2 GAN-based 4x image
  super-resolution).

Stubs list unchanged (`sd3`, `sd3_turbo`, `hunyuan_dit`, `pixart`,
`auraflow`, `kolors`) — none have flipped to `registered=True` since
2026-10-16. Mirror-drift stays byte-identical: `python
tests/mirror_drift.py` → `OK: 32/32  DRIFT: 0`.

Header date bumped to `(as of December 2026):`.

### T1-c `tools/upgrade_research.py`: HF arch-query map is missing 8 arches

`_HF_ARCH_QUERIES` had 27 entries (the state after the 2026-10-16
expansion). The 8 new arches shipped on `main` since then have no
mapping, so a live `huggingface` or `civitai` backend run would
**silently skip** candidate research for exactly the arches the
operator is most actively building out. Same bug class as the 2026-10
fix but with a fresh 8-arch delta.

Added mappings for: `flux2dev` (`flux.2-dev`, `flux2-dev`),
`flux3klein` (`flux.3-klein`, `flux3-klein`, `flux-3-image-klein`),
`krea2` (`krea-2`, `krea2`), `qwen_image` (`qwen-image`,
`qwen-image-edit`, `qwen-image-2`), `minimax_h3` (`minimax-h3`,
`minimax-video`, `hailuo`), `skyreels` (`skyreels`, `skyreels-v2`),
`longcat` (`longcat-video`, `longcat`), `aurasr` (`aura-sr`,
`aurasr`).

The civitai backend uses the same map (per `_HF_ARCH_QUERIES` docstring
comment at `tools/upgrade_research.py:468`), so civitai's full-text
search picks up the new arches too — zero extra wiring.

Also bumped the module docstring's method-count claim from `75 as of
2026-10-16` → `78 as of 2026-12-06`.

**Verification of T1-a through T1-c**

- `pytest tests/` — `57 passed in 8.43s`.
- `python tools/upgrade_research.py --dry-run` — exit `0`, same
  `4 proposals from 5 backends` shape as before the arch-query map
  expansion.
- `python tests/mirror_drift.py` — `OK: 32/32   DRIFT: 0`.
- `python tests/night_maintenance.py --dry-mode --quiet` — exit `0`.
- `python tools/build_builders_manifest.py` — `wrote … (78 methods)`;
  no manifest regen required on disk.

## Tier 2 — model-integration candidates (need human VRAM/quality/risk call)

Sourced via Hugging-Face MCP (`hf_fs search`, `hub_repo_details`).
Numbers below are the HF report at the time of this digest (12
`hub_repo_details` / `hf_fs search` calls).

| Model | Date | Replaces / adds | VRAM (fp16) | Risk | Tier | Integration notes |
|-------|------|-----------------|-------------|------|------|-------------------|
| **Qwen/Qwen-Image-2512** | 2025-12-31 (updated 2026) | Direct successor to `_reg("qwen_image", …)` — the 2511 arch spellcaster just shipped | ~20 GB fp16 (20.4B params) | medium | 2 | 880.7K downloads / 966 likes on the base repo; `unsloth/Qwen-Image-2512-GGUF` has 571K downloads / 422 likes (12-GB-tier path); `lightx2v/Qwen-Image-2512-Lightning` 95K / 223 likes (few-step distill); `alibaba-pai/Qwen-Image-2512-Fun-Controlnet-Union` 77K / 54 likes (ready-made CN pack). `Comfy-Org/Qwen-Image-2.1` (the current repo for `qwen_image`) has 9.1M downloads but 2512 is Qwen's own baseline bump — standard DiT, apache-2.0. Would land non-destructively: new `_reg("qwen_image_2512", …)` beside the existing `_reg("qwen_image", …)` with a shared loader, different VAE naming, and the Lightning LoRA as `turbo_config`. |
| **Lightricks/LTX-2.5** (status check) | 2026-11-26 (updated) | `_reg("ltx", …)` successor — the queued 2026-10-16 download | ~22 GB fp16 (22B params) | medium | 2 | 9.2M downloads / 14435 likes — up from 1.9M / 8035 at 2026-10-16. Dominant open-source video model by every metric. 100 demo spaces live, inc. official Lightricks space, audio+video routes. Still gated=auto, still Tier-3 for the actual download (unchanged `local_action_queue` entry below). Status update only; no new code lands here. |
| **conradlocke/krea2-identity-edit** | 2026-10-16 (updated) | LoRA for `_reg("krea2", …)` — identity-preserving edit | ~2 GB (adapter on top of Krea 2) | low | 2 | 624K downloads / 979 likes. Would wire into `build_krea2_*` family as an identity-preservation option (headswap-adjacent, SFW). Krea-Raw base license applies (same as the base arch spellcaster already registered). `conradlocke/krea2-identity-edit` Space has 279 likes — community-stable. |
| **lvladikov/Krea2-Turbo-Distill-4step-LoRA** | 2026-11-05 | 4-step distill adapter for the `krea2` arch (currently 8-step default) | ~2 GB (adapter) | low | 2 | 25.6K downloads / 232 likes. Would land as `turbo_config` on `_reg("krea2", …)` — similar shape to the Lightning LoRA for Qwen-Image-2.1. If the fleet downloads Krea 2 Raw weights, this LoRA halves the per-image latency for the 12-GB tier. |
| **tencent/Hunyuan3D-2.1** (status check) | 2025-10-17 (updated) | Drop-in for `_reg("hunyuan_3d", …)` | ~16 GB fp16 | medium | 2 | 944.9K downloads / 1434 likes — up from 150K at 2026-10-16. Still the queued 2026-10-16 download; the download ask hasn't been actioned yet. No code change here, Tier-3 queue entry carried over. |
| **kandinskylab/Kandinsky-ImageSR-2.0** | 2026-12-02 | NEW arch — image super-resolution comparator for `supir` / `aurasr` | ~8 GB fp16 (3.96B params) | medium | 2 | 10K downloads / 976 likes in its first 4 days. MIT-licensed (friendlier than SUPIR's weights, same tier as AuraSR). `KandinskyImageSRPipeline` in diffusers so would need a wrapper node to live alongside the existing `build_supir_upscale`. Different quality/style than the GAN-based AuraSR (diffusion-based, closer to SUPIR's shape) — worth benchmarking against SUPIR on damaged-photo fixtures before committing to replace. |
| **facebook/sam-3d-body-dinov3** (status check) | 2025-12-10 (updated recently) | NEW capability — human-mesh recovery from a single image | ~3 GB (DINOv3 backbone) | medium | 2 | 2502 likes / 27K downloads — up from 541 / 8.4K at 2026-10-16. Still gated=manual (approval required). Carried over from 2026-10-16 Tier-2 — decision point unchanged: new `sam3d` arch or extension of `hunyuan_3d` builder set? Human-mesh (SMPL-X) vs. object-mesh (GLB) are different downstream formats. |
| **meituan-longcat/LongCat-Video-Avatar-1.6** | 2026-11-13 | Version-bump for the currently-registered `_reg("longcat", …)` | ~15 GB fp16 | medium | 2 | 9.4K downloads / 373 likes. Operator shipped `longcat` v1-ish between 2026-10-16 and now; 1.6 is the next upstream. `Comfy-Org/LongCat-Video-Avatar` (community repackage) has 72K downloads / 29 likes. Operator decision: is the quality jump worth another ~15 GB on fleet storage? |
| **baidu/Unlimited-SVG** | 2026-12-01 | NEW capability — image → SVG vectorization | ~7 GB fp16 (3.3B deepseek_vl_v2) | medium | 2 | 25K downloads / 2437 likes, currently #4 on `hf://models/trending`. MIT. Would land as a NEW builder family (`build_svg_vectorize` or similar) — no spellcaster arch currently targets SVG output. Different enough from raster-image builders that it probably wants a separate scene group. Operator call: does spellcaster's user base actually need SVG output in GIMP? |
| **alibaba-pai/Qwen-Image-2512-Fun-Controlnet-Union** | 2026-02-13 (updated) | ControlNet Union for the Qwen-Image-2512 arch above | ~2 GB (CN adapter) | low | 2 | 77.8K downloads / 54 likes. Pre-wired companion to the Qwen-Image-2512 integration above — if the operator picks that lane, this unlocks `build_controlnet_gen` on the new arch with zero extra plumbing. |
| **unsloth/Qwen-Image-2512-GGUF** | 2026-10-29 | 12-GB-tier path for the Qwen-Image-2512 integration | ~6-10 GB depending on quant | low | 2 | 571K downloads / 422 likes. Same as the base integration above, just the quantized path. Dominant community format on the Qwen-Image track — fleet should probably prefer this over the fp16 base repo if VRAM < 16 GB. |
| **lightx2v/Qwen-Image-2512-Lightning** | 2026-10-16 | 4-8 step distill LoRA for Qwen-Image-2512 | ~2 GB (LoRA on top of base) | low | 2 | 95K downloads / 223 likes. `lightx2v`-published, same shape as their `Qwen-Image-Edit-2511-Lightning` (which has 968K downloads on the 2511 track). Would wire into the `qwen_image_2512` `turbo_config` for interactive-latency generation. |

### Tier-2 non-model findings

- **Dedup across the Qwen-Image track.** The repo now registers
  `qwen_image` (pointing at Qwen-Image-Edit-2511 per the extras in
  `architectures.py:911-920`). Qwen's own next-gen model is
  `Qwen-Image-2512` (2025-12-31 base, apache-2.0, non-gated, 880.7K
  downloads). Four tracks are in contention on HF right now: 2.1 (now
  Comfy-Org/Qwen-Image-2.1, 9.1M downloads — includes the "2.1"
  distilled edit flow), 2511 (the edit-focused refinement — Comfy-Org
  edit variant has 2M downloads), 2512 (Qwen's new baseline), and
  Turbo (`unsloth/Qwen-Image-2.1-Turbo-GGUF` 2.4M, the fast lane).
  The 2512 is the one Qwen itself is pushing; 2.1 still dominates the
  community volume. Operator decision: pick one lane for the next
  incremental, don't try to ship all four.
- **Z-Image downloads doubled.** `Tongyi-MAI/Z-Image-Turbo` is now at
  5364 likes / 874K downloads (was ~167 / 5.4K at 2026-10-16 across
  derivative repos). `Comfy-Org/Z-Image-Turbo` has 12.24M downloads —
  the `zit` arch is clearly getting community traction. No change
  required (spellcaster already registers it) but the
  `alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1` ControlNet
  queued at 2026-09-22 and still in the Tier-3 queue is now more
  valuable than when it was first filed (135K downloads vs. the
  earlier numbers).

### Tier-2 code follow-up filed, not fixed

- **`DEEP_DIVE.md` L443 / L936 — "9 model architectures" enumeration
  is stale.** Says "9 supported: SD 1.5, SDXL, Illustrious/Pony, ZIT,
  Flux Dev, Flux 2 Klein, Flux Kontext, Chroma, and WAN/LTX for
  video." The on-disk registry has 29 fully-registered arches. The
  "9" claim is a count of listed items (some are merged — Illustrious
  / Pony, WAN / LTX), so bumping the enumeration is a marketing /
  editorial choice about which to list as headliners, not a
  mechanical fact-correction. Downgraded to Tier-2 — the operator
  calls the hero shortlist, not this routine.

## Tier 3 — local action queue (fleet-only, sandbox can't reach)

Carries over the still-open 2026-10-16 entries that have not been
reported as actioned, plus this run's new ones. A local Hermes /
operator process consumes this block mechanically.

```yaml
local_action_queue:
  # ─── New in 2026-12-06 ───────────────────────────────────────────

  - action: download_and_evaluate_model
    target_repo: Qwen/Qwen-Image-2512
    target_host: spark1
    reason: "Qwen's own next baseline past the 2511 arch spellcaster now registers. Non-gated, apache-2.0. 20.4B params, standard DiT. Prefer the unsloth GGUF path on the 12-GB tier."
    command_hint: "huggingface-cli download unsloth/Qwen-Image-2512-GGUF --include '*Q4_K_M*' --local-dir D:\\LLM\\ComfyUI\\models\\unet\\Qwen-Image-2512-GGUF"
    risk: medium

  - action: download_and_evaluate_lora_pack
    target_repo: lightx2v/Qwen-Image-2512-Lightning
    target_host: spark1
    reason: "4-8 step distill LoRA on top of Qwen-Image-2512. Depends on the Qwen-Image-2512 base download above. Would wire into turbo_config on a future _reg('qwen_image_2512', ...) entry."
    command_hint: "huggingface-cli download lightx2v/Qwen-Image-2512-Lightning --local-dir D:\\LLM\\ComfyUI\\models\\loras\\Qwen-Image-2512-Lightning"
    risk: low

  - action: download_and_evaluate_controlnet
    target_repo: alibaba-pai/Qwen-Image-2512-Fun-Controlnet-Union
    target_host: spark1
    reason: "ControlNet Union for Qwen-Image-2512. Depends on the Qwen-Image-2512 base. Enables build_controlnet_gen on the new arch with no extra wiring."
    command_hint: "huggingface-cli download alibaba-pai/Qwen-Image-2512-Fun-Controlnet-Union --local-dir D:\\LLM\\ComfyUI\\models\\controlnet\\Qwen-Image-2512-Fun-Union"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: conradlocke/krea2-identity-edit
    target_host: spark2
    reason: "Identity-preserving edit LoRA for the krea2 arch already registered. 624K community downloads, 979 likes. Would unlock build_krea2_identity_edit / headswap-adjacent flow."
    command_hint: "huggingface-cli download conradlocke/krea2-identity-edit --local-dir D:\\LLM\\ComfyUI\\models\\loras\\Krea2-Identity-Edit"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: lvladikov/Krea2-Turbo-Distill-4step-LoRA
    target_host: spark2
    reason: "4-step distill LoRA for Krea 2 Raw. Halves per-image latency on 12-GB-tier hosts. Would land as turbo_config on _reg('krea2', ...)."
    command_hint: "huggingface-cli download lvladikov/Krea2-Turbo-Distill-4step-LoRA --local-dir D:\\LLM\\ComfyUI\\models\\loras\\Krea2-Turbo-4step"
    risk: low

  - action: download_and_evaluate_model
    target_repo: kandinskylab/Kandinsky-ImageSR-2.0
    target_host: spark1
    reason: "NEW super-resolution model, MIT license, 4B params, diffusers:KandinskyImageSRPipeline. Benchmark against SUPIR on damaged-photo fixtures before deciding whether to wire a new build_kandinsky_sr or point supir's method at it."
    command_hint: "huggingface-cli download kandinskylab/Kandinsky-ImageSR-2.0 --local-dir D:\\LLM\\ComfyUI\\models\\kandinsky-sr\\2.0"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: meituan-longcat/LongCat-Video-Avatar-1.6
    target_host: unknown
    reason: "Version bump for the longcat arch already registered. ~15 GB on fleet storage; decide whether 1.6 outperforms current enough to retire the previous weights."
    command_hint: "huggingface-cli download meituan-longcat/LongCat-Video-Avatar-1.6 --local-dir D:\\LLM\\ComfyUI\\models\\longcat\\v1.6"
    risk: medium

  - action: evaluate_new_capability
    target_repo: baidu/Unlimited-SVG
    target_host: unknown
    reason: "NEW capability — image to SVG vectorization. Not a replacement for any existing arch; would require a new builder family and new scene group. Operator should first decide whether GIMP users want SVG output before fleet storage lands this."
    command_hint: "huggingface-cli download baidu/Unlimited-SVG --local-dir D:\\LLM\\ComfyUI\\models\\unlimited-svg"
    risk: medium

  # ─── Carried over from 2026-10-16 (still open, re-filing) ────────

  - action: download_and_evaluate_model
    target_repo: Lightricks/LTX-2.5
    target_host: unknown
    reason: "Status: now at 9.2M downloads / 14435 likes (up from 1.9M / 8035 on 2026-10-16). Direct upgrade path for _reg('ltx', ...). Gated=auto; still needs HF login the sandbox doesn't have. STILL OPEN after two digests — flagging for operator decision this cycle."
    command_hint: "huggingface-cli login  # once, then:\nhuggingface-cli download Lightricks/LTX-2.5 --local-dir D:\\LLM\\ComfyUI\\models\\ltx\\LTX-2.5"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/hunyuan3D_2.1_repackaged
    target_host: spark1
    reason: "Status: 944.9K downloads / 1434 likes on the base tencent/Hunyuan3D-2.1 (up from 150K / 1434). Drop-in for existing _reg('hunyuan_3d', ...). Still open from 2026-10-16."
    command_hint: "huggingface-cli download Comfy-Org/hunyuan3D_2.1_repackaged --local-dir D:\\LLM\\ComfyUI\\models\\hunyuan3d\\2.1"
    risk: medium

  - action: download_and_evaluate_controlnet
    target_repo: alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1
    target_host: spark2
    reason: "Enables build_controlnet_gen on the zit arch (currently an empty cn list). Now at 135K downloads / 480 likes. Still open from 2026-10-16."
    command_hint: "huggingface-cli download alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1 --local-dir D:\\LLM\\ComfyUI\\models\\controlnet\\Z-Image-Turbo-Fun-Union-2.1"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen
    target_host: spark1
    reason: "Depends on LTX-2.5 base download above. Alpha-matte / background removal adapter, ~2 GB, no new base weights."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Alpha-Gen"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler
    target_host: spark1
    reason: "Spatial upscaler adapter on LTX-2.5. Also depends on the LTX-2.5 base. ~2 GB. Pairs with existing supir image upscaler for a full video+image upscale set."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Upscaler"
    risk: low

  - action: audit_sam3_version_on_fleet
    target_repo: facebook/sam3
    target_host: unknown
    reason: "build_sam3_segment uses the SAM3Segment ComfyUI node — this audit confirms which SAM3 weights that node is actually loading (3.0 vs 3.1 vs still-on-sam2). One-liner on each fleet host; no download yet, just a path check. Still-open from 2026-10-16."
    command_hint: "powershell -c \"Get-ChildItem D:\\LLM\\ComfyUI\\models -Recurse -Filter 'sam3*' | Select-Object FullName,Length\""
    risk: low

  - action: download_and_evaluate_model
    target_repo: facebook/sam3.1
    target_host: spark1
    reason: "Status: 78K downloads / 1819 likes (gated=manual). Comfy-Org/sam3.1 repackage at 560K downloads / 137 likes is the non-gated alternative. Weights-only drop-in for build_sam3_segment, pending the audit above. Still open from 2026-10-16."
    command_hint: "huggingface-cli download Comfy-Org/sam3.1 --local-dir D:\\LLM\\ComfyUI\\models\\sam3\\sam3.1"
    risk: low

  - action: evaluate_sam3d_adjunct
    target_repo: facebook/sam-3d-body-dinov3
    target_host: unknown
    reason: "SAM 3D for human-mesh from a single image, now 2502 likes (up from 541). Still gated=manual. Still open from 2026-10-16 — decision point unchanged (new sam3d arch vs. extension of hunyuan_3d builder set)."
    command_hint: "huggingface-cli download facebook/sam-3d-body-dinov3 --local-dir D:\\LLM\\ComfyUI\\models\\sam-3d\\body"
    risk: medium

  - action: rerun_upgrade_research_from_lan
    target_repo: null
    target_host: unknown
    reason: "Cloud sandbox egress proxy denies HF + civitai direct CONNECT (403), so tools/upgrade_research.py's live backends fall back to skeleton mode. This run's T1-c now gives the HF arch-query map 8 more arches to probe when the tool DOES run from the LAN (total 35)."
    command_hint: "python tools/upgrade_research.py --backends huggingface,civitai,comfy_manager,local_index"
    risk: low

  - action: audit_retirable_weights
    target_repo: null
    target_host: unknown
    reason: "If LTX-2.5 replaces LTXV-2.3, Flux-3-Klein supersedes Flux-2-Klein on fleet storage, Qwen-Image-2512 lands, or LongCat-Video-Avatar-1.6 replaces the earlier longcat weights — the older weights on D:\\LLM should be flagged for retirement. tools/audit_disk_vs_registry.py (named in prior Tier-3 queues) is STILL not written — drafting it is the natural next Tier-1 target."
    command_hint: "python tools/audit_disk_vs_registry.py  # tool does not yet exist; drafting candidate for the next digest's Tier-1."
    risk: low

  - action: download_and_evaluate_model
    target_repo: black-forest-labs/flux-3-image-klein-comfy
    target_host: spark1
    reason: "Status: 848K downloads / 4209 likes on the -comfy variant, 122K / 1199 on the base; the operator may have already downloaded this between 2026-10-16 and now given that _reg('flux3klein', ...) is live. If NOT already on the fleet, this is the gated-auto download that unblocks the live arch."
    command_hint: "huggingface-cli login  # once, if not already\nhuggingface-cli download black-forest-labs/flux-3-image-klein-comfy --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\flux-3-image-klein"
    risk: medium
```

## Follow-ups filed as future Tier-1 candidates

Items observed but not fixed in this run — scope-larger-than-safe or
needing the operator's read first.

1. **`tools/audit_disk_vs_registry.py` is now a two-digest-old TODO.**
   Named in the 2026-09-22 and 2026-10-16 Tier-3 queues, still not
   written. The gap matters more now than it did a month ago: Flux 3
   Klein is on disk (arch is live), Qwen-Image-2512 is coming,
   LongCat-1.6 is in the queue — the retirable-weights question
   graduates from theoretical to real this cycle. Writing it is a
   ~100-line Tier-1 candidate: parse `architectures.py` for
   `registered=True` arch names, walk `ComfyUI/models/*` on a fleet
   host, print paths whose basename matches no live arch key. Saved
   for a future digest where the cloud sandbox has no other Tier-1
   candidate competing for the branch budget.

2. **Transport fallback for `tools/upgrade_research.py`.** Same gap
   the 2026-09-22 and 2026-10-16 digests flagged: the tool's HF and
   civitai backends use `urllib` which the cloud proxy 403s.
   Teaching the `huggingface` backend to prefer an MCP transport when
   one is available would let *this* routine run the ranked backend
   from the cloud instead of the skeleton one. Doable but broadens
   the tool's dependency surface (would need an MCP client
   in-process or a sidecar), so still not shipped. The arch-query
   map's T1-c expansion each digest is the stop-gap: at least when
   the tool DOES eventually run from the LAN, the coverage is
   current.

3. **DEEP_DIVE "9 architectures" shortlist.** See the Tier-2
   non-model finding above. Not a rote number-swap, needs the
   operator's editorial call.

4. **`flux2klein` → `flux3klein` retirement path.** 2026-10-16's #3
   is still open. `_reg("flux2klein", …)` and `_reg("flux3klein",
   …)` both live in `architectures.py` today. Project style has been
   to keep older arches registered under backward names so existing
   calibrations don't orphan; retiring `flux2klein` would break that
   contract. No change this run, re-filing for the operator's
   future call.

5. **Qwen-Image track lane decision.** See Tier-2 non-model
   findings. Four variants in contention (2.1 / 2511 / 2512 / Turbo)
   — pick one before the fleet downloads all four.

---

_This digest was produced automatically by the `Ecosystem Research
Digest` scheduled task. Sources: HF MCP `hf_fs search`,
`hub_repo_details`, `hf_fs ls hf://models/trending`;
local `tools/upgrade_research.py --dry-run`; AST scans of
`architectures.py`, `workflows.py`, `builders_manifest.json`;
`pytest tests/`._
