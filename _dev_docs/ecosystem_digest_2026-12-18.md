# Ecosystem digest — 2026-12-18

Every-48h cloud-side research + maintenance sweep. Baseline:
`origin/main` (sha `b7d82d1`). Branch: `claude/adoring-allen-tfcp2d`.

## Delivery notes

- **Previous digest status.** The 2026-10-16 digest *did* land on main
  (sha `75ef09a`, bringing main's `README.md` status line to "October
  2026" and the `architectures.py` enumeration to 21-registered + 6
  stubs). **Since then nothing has merged.** As of this run, the
  repository has **41 open PRs with "ecosystem" / "digest" / "2026-1x"
  in the title**, the oldest `2026-09-04`, the newest `2026-12-16` —
  this run adds a 42nd. See the *dominant finding* below.
- **Routine health.** `tools/upgrade_research.py` is present and
  `--dry-run` exits `0` (`4 proposals from 5 backends`, methods in
  scope now `78`, up from `75` on 2026-10-16). No skeleton draft needed
  this run. The tool's own stale method-count claim (`75 as of
  2026-10-16`) and its `_HF_ARCH_QUERIES` map (only 27 of the 35
  registered arches) are this run's Tier-1-c fix.
- **Egress still proxy-walled.** The cloud sandbox's HTTPS proxy still
  denies direct CONNECT to `huggingface.co` / `civitai.com`, so the
  live `backend_huggingface` / `backend_civitai` paths of
  `tools/upgrade_research.py` still return nothing from here;
  Hugging-Face MCP (`hf_fs`, `hub_repo_details`) is the live path from
  the cloud. ~7 MCP calls spent of the ~25 soft budget.
- **Gmail / Google-Drive MCP** — not called this run; the digest is
  delivered as the PR itself.
- **Leak-check CI** — this PR touches only `README.md`,
  `architectures.py` × 2, `tools/upgrade_research.py`,
  `_dev_docs/ecosystem_digest_2026-12-18.md`, and the auto-generated
  `_dev_docs/upgrade_research/2026-W51.{md,json}` tool output. None of
  these surfaces are historically leak-pattern-hostile; pre-flight
  grep of `.githooks/leak-patterns` against the diff is clean.

## Dominant finding — the backlog is now the task

**41 open ecosystem/digest PRs.** The 2026-09-22 digest flagged
"ten open digests, pause the routine or merge one"; the 2026-10-16
digest noted this resolved (10-PR harvest merged in sha `2ebdf38`,
plus the Oct-16 single-PR). *That resolution did not stick.* Between
2026-10-18 and 2026-12-16 the routine fired 30+ more times and every
PR has stacked. The ones I sampled (`#204` — `2026-11-06`, `#210` —
`2026-11-18`, `#218` — `2026-12-04`, `#223` — `2026-12-16`) are
near-duplicates: each bumps the README status line one month forward,
each refreshes the `architectures.py` enum against the current
registry, each extends `_HF_ARCH_QUERIES` to cover whatever arches
landed in the registry since the last digest. In other words, **the
PRs are each doing exactly what I am doing in this PR** — and none of
them are landing.

This is now the single most actionable observation the routine can
produce, and it's filed as Tier-1 *for the operator* rather than
Tier-1 *in the diff* because the operator is the only one who can
push the "merge" button. See the **Operator consolidation path**
at the end.

Everything below still happens — the routine still ships its own PR,
because a routine that skips its work on backlog-pressure makes the
backlog opaque — but the primary ask of the 2026-12-18 run is the
consolidation path, not the diff.

## Tier 1 — fixes applied in this commit

Every finding here is a **safe, mechanical, in-repo change** whose fix
is in this branch and whose regression suite passes (`pytest tests/` →
57/57, `python tests/mirror_drift.py` → OK 32/32 DRIFT 0,
`python tools/upgrade_research.py --dry-run` → exit 0,
`python tools/build_builders_manifest.py --check` → `manifest fresh (78
methods)`).

### T1-a `README.md`: front-page status is two months stale

`📣 Status — October 2026` on the hero banner on `origin/main`. Today
is 2026-12-18. Bumped to `📣 Status — December 2026`. News/Focus/Next
copy left as-is — all still describes past-tense "landed" items that
remain true today (installer self-healing, LM Studio prompt
enhancement, mirror sync, DaVinci Resolve plugin still in test).

### T1-b `architectures.py` docstring: enumeration + date

Both mirrored copies of `architectures.py` carry the module-level
`SUPPORTED ARCHITECTURES (as of October 2026):` block. That block
listed **21 fully-registered + 6 stubs = 27 arches** at the 2026-10-16
freeze. The current registry has **29 fully-registered + 6 stubs = 35
arches** (`grep -c "^_reg(" comfyui-spellcaster/spellcaster_core/architectures.py`
→ 35; `grep -c "registered=False"` → 6). The new arches not in the
old enumeration are:

- Image: `flux2dev` (`_reg` at line 768), `flux3klein` (line 813),
  `krea2` (line 865), `qwen_image` (line 911).
- Video: `minimax_h3` (line 1336), `skyreels` (line 1354),
  `longcat` (line 1371).
- Other: `aurasr` (line 1383).

Bumped the header to `(as of December 2026):` and expanded the list
with these 8 new registrations. Mirror-drift stays byte-identical
(same edit applied to both copies; `python tests/mirror_drift.py` →
`OK: 32/32  DRIFT: 0`).

### T1-c `tools/upgrade_research.py`: HF arch-query map is missing 8 arches, and the method-count claim is stale

The 2026-10-16 digest patched 11 holes in `_HF_ARCH_QUERIES`; 8 more
have opened since. Entries missing on main:

`flux2dev`, `flux3klein`, `krea2`, `qwen_image`, `minimax_h3`,
`skyreels`, `longcat`, `aurasr`.

For each of those arches, `_hf_query_for_method(build_<arch>_*)`
returned `None`, so a live `huggingface` or `civitai` backend run
would **silently skip** candidate research for them — including for
the two arches that most need cross-vendor sweeping right now
(`qwen_image` → see Tier 2 for the `Qwen-Image-2512` migration;
`flux3klein` → the direct successor the Oct-16 digest filed as a
Tier-2 integration candidate).

Added mappings. Also updated the stale "70 at the time of that pass,
75 as of 2026-10-16" line in the module docstring (line 7) to include
"78 as of 2026-12-18".

Verification: `python tools/upgrade_research.py --dry-run` still
exits 0, same `4 proposals from 5 backends` output shape.

**Verification of T1-a through T1-c**

- `python -m pytest tests/` — `57 passed in 7.17s`.
- `python tools/upgrade_research.py --dry-run` — exit `0`, same shape
  as before the arch-query map expansion.
- `python tests/mirror_drift.py` — `OK: 32/32   DRIFT: 0`.
- `python tools/build_builders_manifest.py --check` —
  `manifest fresh (78 methods)`.

## Tier 2 — model-integration candidates (need human VRAM/quality/risk call)

Sourced via Hugging-Face MCP (`hf_fs`, `hub_repo_details`,
`hfnlweb`). Numbers below are the HF report at the time of this
digest.

| Model | Date | Replaces / adds | VRAM (fp16) | Risk | Tier | Integration notes |
|-------|------|-----------------|-------------|------|------|-------------------|
| **Qwen/Qwen-Image-2512** | 2026-12 (year-coded release) | Direct successor to `qwen_image` arch (`architectures.py:911`) — resolves the 2026-10-16 digest's "pick a lane: base vs Turbo" question by superseding both | ~20 GB fp16 (20.4B params), ~10 GB fp8 | medium | 2 | **893K downloads / 977 likes** on base repo; `unsloth/Qwen-Image-2512-GGUF` 589K/421; `lightx2v/Qwen-Image-2512-Lightning` 109K/224 (few-step distill); `alibaba-pai/Qwen-Image-2512-Fun-Controlnet-Union` 66K/54. Apache-2.0, two inference providers. **If `qwen_image` lands on the fleet, land 2512, not 2.1 — community has migrated.** Supersedes two Tier-2 rows from 2026-10-16. |
| **ideogram-ai/Ideogram-4.6-dev-Comfy** | 2026-12-09 | **NEW arch — not in registry.** Image-to-image + text-to-image + image-editing (Ideogram's magic-prompt + typography strength) | ~12 GB (architecture undocumented) | medium | 2 | 452K dl / 1266 likes in ~9 days. Diffusion-single-file → drops into `ComfyUI/models/checkpoints/`. Gated=auto so fleet needs `huggingface-cli login`. GGUF variants exist (`Abiray/Ideogram-4.6-dev-GGUF` 72K dl). License `other` — review before fleet. Would be a new `_reg("ideogram46", ...)` plus a `build_ideogram46_*` family. |
| **Lightricks/LTX-2.5** | 2026-11-26 | Base for `_reg("ltx", ...)`; still Tier-3 from 2026-10-16 but now overwhelmingly adopted | — | medium | 2 | **3.37M dl / 16164 likes** on base (was 1.9M / 8035 in Oct — ~75% growth in 2 months). Gated=auto. `unsloth/LTX-2.5-GGUF` 727K dl / 82 likes for the 12-GB tier. No LTX-3 on HF yet. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Colorization** | 2026-11-26 | NEW `build_ltx_colorize_video` method against ltx | ~2 GB (adapter) | low | 2 | 159K dl / 26 likes. Depends on LTX-2.5 base. Joins the Alpha-Gen / Spatial-Upscaler / Refine / Ingredients lineup from 2026-10-16. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render** | 2026-11-26 | NEW `build_ltx_layout_render` — compose from layout boxes | ~2 GB (adapter) | low | 2 | 31K dl / 232 likes. Depends on LTX-2.5 base. |
| **Lightricks/LTX-2.5-22b-IC-LoRA-SDR-To-HDR** | 2026-11-26 | NEW `build_ltx_sdr_to_hdr_video` method | ~2 GB (adapter) | low | 2 | 23K dl / 80 likes. Depends on LTX-2.5 base. |
| **Comfy-Org/sam3.1** | 2026-09-23 | ComfyUI-repackaged weights-only swap for `build_sam3_segment` (`workflows.py:7014`) | ~2 GB | low | 2 | **1.7M dl / 141 likes.** Diffusion-single-file packaging. **Resolves the 2026-10-16 digest's open "does the SAM3Segment node load 3.1 weights" audit** — Comfy-Org's own packaging confirms yes. Previously Tier-2 under `facebook/sam3.1`; the Comfy-Org packaging is the one to actually deploy. |
| **facebook/sam3** | 2025-11-20 | Baseline — still the dominant mask-gen model | ~2 GB | low | 2 | **1.11M dl / 8981 likes.** `build_sam3_segment` wire is already in place; weights-on-fleet audit still pending (Tier 3). |
| **facebook/sam-3d-body-dinov3** | 2025-12-10 | NEW `sam3d_body` builder family — image-to-SMPL-X human mesh | ~3 GB | medium | 2 | **3416 likes** (from 541 in Oct) / 29K dl — growth rate confirms the Oct-16 Tier-2 filing. Different task than Hunyuan3D object mesh. Decision: new arch `sam3d_body`, or extend `hunyuan_3d` with a second builder family. |
| **conradlocke/krea2-identity-edit** | 2026-10-16 | NEW `build_krea2_identity_edit` — identity-preserving portrait edit on krea2 | ~2 GB (adapter) | low | 2 | 282K dl / 991 likes. Depends on `krea2` base already registered at `architectures.py:865`. |
| **Omnico/Krea2_turbo_diff_loras** | 2026-11-15 | Few-step distill LoRAs for krea2 (fast companion to `krea2` base) | ~2 GB per LoRA | low | 2 | 831K dl / 96 likes. If `krea2` ships with full-quality default, this is the few-step default for the 12-GB tier. |
| **meituan-longcat/LongCat-Video-Avatar-1.6** | 2026-11-13 | Direct successor for `_reg("longcat", ...)` | ~15 GB (unknown — audio-text-to-video multimodal) | medium | 2 | 14.3K dl / 394 likes on base; `Comfy-Org/LongCat-Video-Avatar` 142K dl / 30 likes is the Comfy drop-in. Audio-driven avatar video. MIT license. **Check whether the fleet's current `longcat` wire is Avatar-1.5 or the plain Video base before migration** — if plain Video, the Avatar arm is a NEW builder family, not a swap. |
| **nphSi/Z-Image-Lora** | 2026-12-17 | **Index** of lookalike-LoRAs for `zit` arch (not a single LoRA) | ~0 (adapter pack) | low | 2 | **2.7M dl / 182 likes** (one-day-old, growing fast). Published as a Space-backed lookalike index. For spellcaster's LoRA calibration pipeline (`lora_calibrations_sfw.json`), this is a goldmine of zit-compatible LoRAs to screen. Apache-2.0. |

### Tier-2 non-model findings

- **Apple FLiTo (2026-12-17, 351 likes, 0 dl — too fresh).** Gaussian-splatting
  image-to-3D. Alternate output format (3DGS vs mesh) to `hunyuan_3d` /
  `sam-3d-objects`. Watch next cycle; not actionable yet.
- **Dedup — Qwen-Image track collapses.** The 2026-10-16 digest asked
  "pick a lane: base vs Turbo"; `Qwen-Image-2512` has already settled
  the question by eclipsing both (893K dl on base vs. ~17K on the 2.1
  base this time last cycle, 494K on the 2.1-Turbo distill). The Oct
  entries (`Qwen/Qwen-Image-2.1`, `Qwen/Qwen-Image-2.1-Turbo`,
  `Comfy-Org/Qwen-Image-2.1`, `abenzerps/Qwen-Image-2.1-GGUF`,
  `unsloth/Qwen-Image-2.1-Turbo-GGUF`) are all superseded. Future
  Tier-3 queue entries should name `Qwen-Image-2512`, not `2.1`.
- **Apple-silicon lane — no update.** Still no news on a MLX-native
  path for any of the registered arches. Not a blocker; recording so
  the question doesn't lapse.

## Tier 3 — local action queue (fleet-only, sandbox can't reach)

Carries over the still-open 2026-10-16 entries not reported as
actioned (none have been confirmed done), updates the ones whose
preferred source changed, and files this run's new ones. A local
Hermes / operator process consumes this block mechanically.

```yaml
local_action_queue:
  # ─── New in 2026-12-18 ────────────────────────────────────────────

  - action: download_and_evaluate_model
    target_repo: Qwen/Qwen-Image-2512
    target_host: spark1
    reason: "Qwen-Image-2512 supersedes BOTH Qwen-Image-2.1 and Qwen-Image-2.1-Turbo from the 2026-10-16 queue. 893K downloads / 977 likes on base. Apache-2.0. Prefer unsloth/Qwen-Image-2512-GGUF for the 12-GB tier (589K dl) and lightx2v/Qwen-Image-2512-Lightning for the few-step distill (109K dl)."
    command_hint: "huggingface-cli download unsloth/Qwen-Image-2512-GGUF --include '*Q4_K_M*' --local-dir D:\\LLM\\ComfyUI\\models\\unet\\Qwen-Image-2512-GGUF"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/sam3.1
    target_host: spark1
    reason: "Resolves the 2026-10-16 queue's audit_sam3_version_on_fleet entry. Comfy-Org has packaged SAM 3.1 for direct drop-in under the existing SAM3Segment ComfyUI node — no node-pack update needed. 1.7M downloads. Replaces the facebook/sam3.1 entry from the Oct queue because Comfy-Org packaging is the ComfyUI-native one."
    command_hint: "huggingface-cli download Comfy-Org/sam3.1 --local-dir D:\\LLM\\ComfyUI\\models\\sam3\\sam3.1"
    risk: low

  - action: download_and_evaluate_model
    target_repo: ideogram-ai/Ideogram-4.6-dev-Comfy
    target_host: spark2
    reason: "Ideogram 4.6 Dev is a NEW arch not in the registry — the operator call this needs is whether to add _reg('ideogram46', ...) + a builder family. 452K downloads / 1266 likes in 9 days. License is 'other' (not apache-2.0) — read terms before fleet download. Gated=auto, needs huggingface-cli login."
    command_hint: "huggingface-cli login  # once, if not already\nhuggingface-cli download ideogram-ai/Ideogram-4.6-dev-Comfy --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\ideogram-4.6-dev"
    risk: medium

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Colorization
    target_host: spark1
    reason: "Colorization adapter on LTX-2.5. Depends on LTX-2.5 base (still Tier-3 from Oct). ~2 GB. Unlocks a build_ltx_colorize_video builder."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Colorization --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Colorization"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render
    target_host: spark1
    reason: "Layout-boxes-to-rendered-video adapter on LTX-2.5. Depends on LTX-2.5 base. ~2 GB. Unlocks a build_ltx_layout_render builder."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Layout"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-SDR-To-HDR
    target_host: spark1
    reason: "SDR-to-HDR adapter on LTX-2.5. Depends on LTX-2.5 base. ~2 GB. Unlocks a build_ltx_sdr_to_hdr_video builder."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-SDR-To-HDR --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-SDR-HDR"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: conradlocke/krea2-identity-edit
    target_host: spark2
    reason: "Identity-preserving portrait-edit adapter on krea2 base already registered at architectures.py:865. 282K dl / 991 likes. ~2 GB."
    command_hint: "huggingface-cli download conradlocke/krea2-identity-edit --local-dir D:\\LLM\\ComfyUI\\models\\loras\\krea2-identity-edit"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Omnico/Krea2_turbo_diff_loras
    target_host: spark2
    reason: "Few-step distill LoRAs for krea2. 831K dl. If krea2 defaults to full-quality on the 24-GB tier, this is the 12-GB tier's few-step companion."
    command_hint: "huggingface-cli download Omnico/Krea2_turbo_diff_loras --local-dir D:\\LLM\\ComfyUI\\models\\loras\\krea2-turbo"
    risk: low

  - action: audit_longcat_arm
    target_repo: null
    target_host: unknown
    reason: "_reg('longcat', ...) was added since 2026-10-16 but the digest doesn't record whether the fleet wire is LongCat-Video base or LongCat-Video-Avatar. Before considering meituan-longcat/LongCat-Video-Avatar-1.6 as a swap, confirm which arm is deployed. One-liner path check on each host."
    command_hint: "powershell -c \"Get-ChildItem D:\\LLM\\ComfyUI\\models -Recurse -Filter '*longcat*' | Select-Object FullName,Length\""
    risk: low

  - action: screen_zit_lora_index
    target_repo: nphSi/Z-Image-Lora
    target_host: unknown
    reason: "nphSi/Z-Image-Lora is a 2.7M-dl lookalike-LoRA INDEX for zit arch. Feed it to spellcaster's lora_calibrations_sfw.json calibration pipeline to screen which entries are worth fleet-downloading. Pure LoRA — no base-weight dependency."
    command_hint: "python tools/screen_lora_index.py --source nphSi/Z-Image-Lora --arch zit  # tool does not yet exist; a drafting candidate for a future Tier-1."
    risk: low

  # ─── Carried over from 2026-10-16 (still open, re-filing with updates) ─

  - action: download_and_evaluate_model
    target_repo: black-forest-labs/flux-3-image-klein-comfy
    target_host: spark1
    reason: "Flux 3 Klein is already registered at architectures.py:813 in the repo (new since Oct 16) but the weights-on-fleet half is still open. Direct successor to _reg('flux2klein', ...). Gated=auto."
    command_hint: "huggingface-cli login  # once, if not already\nhuggingface-cli download black-forest-labs/flux-3-image-klein-comfy --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\flux-3-image-klein"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Lightricks/LTX-2.5
    target_host: unknown
    reason: "Direct upgrade path for _reg('ltx', ...). HF now shows 3.37M downloads / 16164 likes on the base repo — ~75% growth in 2 months, confirming dominance. Gated=auto. No LTX-3 on HF yet."
    command_hint: "huggingface-cli login  # once\nhuggingface-cli download Lightricks/LTX-2.5 --local-dir D:\\LLM\\ComfyUI\\models\\ltx\\LTX-2.5"
    risk: medium

  - action: audit_sam3_version_on_fleet
    target_repo: facebook/sam3
    target_host: unknown
    reason: "Carried from Oct queue — path check to confirm whether build_sam3_segment is loading 3.0 or 3.1 weights. Pair with the new Comfy-Org/sam3.1 download entry above."
    command_hint: "powershell -c \"Get-ChildItem D:\\LLM\\ComfyUI\\models -Recurse -Filter 'sam3*' | Select-Object FullName,Length\""
    risk: low

  - action: evaluate_sam3d_adjunct
    target_repo: facebook/sam-3d-body-dinov3
    target_host: unknown
    reason: "SAM 3D body — image-to-SMPL-X human mesh. Likes grew 541 → 3416 in 2 months, confirming the Oct filing. Still a NEW builder-family decision (new arch sam3d_body vs. extend hunyuan_3d)."
    command_hint: "huggingface-cli download facebook/sam-3d-body-dinov3 --local-dir D:\\LLM\\ComfyUI\\models\\sam-3d\\body"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/hunyuan3D_2.1_repackaged
    target_host: spark1
    reason: "Carried from Oct queue. Drop-in for existing _reg('hunyuan_3d', ...). No change in status since Oct — still needs node-list audit before the swap."
    command_hint: "huggingface-cli download Comfy-Org/hunyuan3D_2.1_repackaged --local-dir D:\\LLM\\ComfyUI\\models\\hunyuan3d\\2.1"
    risk: medium

  - action: download_and_evaluate_controlnet
    target_repo: alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1
    target_host: spark2
    reason: "Carried from Oct queue. Enables build_controlnet_gen on the zit arch (currently an empty cn list)."
    command_hint: "huggingface-cli download alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1 --local-dir D:\\LLM\\ComfyUI\\models\\controlnet\\Z-Image-Turbo-Fun-Union-2.1"
    risk: low

  - action: rerun_upgrade_research_from_lan
    target_repo: null
    target_host: unknown
    reason: "Cloud sandbox egress proxy denies HF + civitai direct CONNECT (403), so tools/upgrade_research.py's live backends fall back to skeleton mode. This run's T1-c now gives the HF arch-query map 8 more arches to probe when the tool DOES run from the LAN, so the first LAN run after this merges should produce a much richer proposal set."
    command_hint: "python tools/upgrade_research.py --backends huggingface,civitai,comfy_manager,local_index"
    risk: low

  - action: audit_retirable_weights
    target_repo: null
    target_host: unknown
    reason: "Still-open from Oct. If LTX-2.5 replaces LTXV-2.3 and Flux-3-Klein replaces Flux-2-Klein and Qwen-Image-2512 replaces Qwen-Image-2.1-Turbo, older weights on D:\\LLM should be flagged for retirement. See follow-up #1 — audit_disk_vs_registry.py is still unwritten."
    command_hint: "python tools/audit_disk_vs_registry.py  # tool does not yet exist; drafting candidate for a future Tier-1."
    risk: low
```

## Operator consolidation path — the real ask of this run

**Problem.** 41 open ecosystem/digest PRs since 2026-09-04, 38 of
them since the last merge on 2026-10-16. Each one is near-redundant
with the next; they all target the same ~4 surfaces (`README.md`
status line, `architectures.py` enum, `_HF_ARCH_QUERIES`, a dated
digest file in `_dev_docs/`).

**Why this is bad.** The *point* of the routine is to leave the repo
in a measurably better state on every run; it is *structurally
impossible* for it to do that when every PR is left open. The
Tier-1-c arch-query fix in this PR, for example, will be redone
verbatim by the 2026-12-20 run two days from now, and the 2026-12-22
run four days from now, forever — because none of them merge.

**Suggested resolution.** Two safe options:

1. **Harvest-and-close.** Pick the newest digest PR that passes CI,
   merge it, and `gh pr close --comment "superseded by #N" …` all
   the older ones. Low risk — these are docs + registry-metadata
   fixes, each PR is self-contained, there's no cross-PR dependency
   worth preserving. The 2026-09-22 digest's #5 followup used this
   pattern (10 PRs → one merged) and it worked. This is what the
   2026-10-16 digest expected to be the recurring pattern but was
   never systematized.

2. **Pause the routine.** Edit the scheduled task config to pause
   it until the backlog is below some threshold (say ≤ 3 open
   digest PRs). The routine's own prompt tells it to leave the
   repo measurably better; if its output isn't being consumed,
   running it more does the opposite.

If this PR (`2026-12-18`) is the one harvested, that is fine —
its Tier-1 diff supersedes everything in PRs #204–#223. If a
different one is harvested, that is also fine — the Tier-1 diff
is the same tiny ~50-line surface.

## Follow-ups filed as future Tier-1 candidates

1. **`tools/audit_disk_vs_registry.py` is still a TODO.** Named in
   prior Tier-3 queues (two consecutive digests now) but never
   written. ~100-line tool: read `architectures.py` + walk
   `ComfyUI/models/*`, print paths matching `registered=True` arches
   that have more than one weights candidate on disk. Drafting it
   is a safe Tier-1 for the first digest that can get merged,
   because its only runtime dependency is a local filesystem walk
   — zero network, zero fleet contact.

2. **`tools/screen_lora_index.py` is a new TODO.** Needed to consume
   the nphSi/Z-Image-Lora index entry filed in this run's Tier-3.
   Also fleet-local, zero network.

3. **Transport fallback for `tools/upgrade_research.py`.** Same gap
   the Oct-16 and Sep-22 digests flagged — HF/civitai backends use
   `urllib`, cloud proxy 403s them. Teaching the `huggingface`
   backend to prefer an MCP transport when one is available would
   let this routine run the ranked backend from the cloud instead
   of the skeleton one. Broadens the tool's dependency surface
   (needs an MCP client in-process or a sidecar), so still not
   shipped here.

4. **`Qwen-Image-2512` migration path.** The Oct-16 digest already
   filed `_reg("qwen_image", ...)` as a pending Tier-2 integration;
   `Qwen-Image-2512` now makes that decision point concrete rather
   than hypothetical. Future Tier-1 can add the real sampler config
   + `supported_methods` list once operator confirms the fleet has
   downloaded the weights.

5. **New-arch question — Ideogram 4.6 Dev.** 452K dl in 9 days with
   no equivalent currently registered. If the operator decides to
   add it, the arch-registration pattern is already well-established
   (see the Dec additions `flux3klein`, `krea2`, `qwen_image` which
   all landed in that same model-registration-only shape).

6. **Backlog decision — unresolved.** 2026-09-22's #5 expected to be
   a one-off; the Oct-16 digest said it had resolved itself; this
   run documents that the resolution did not stick. See the
   **Operator consolidation path** above.

---

_This digest was produced automatically by the `Ecosystem Research
Digest` scheduled task. Sources: HF MCP `hf_fs`, `hub_repo_details`;
local `tools/upgrade_research.py --dry-run`; AST scans of
`architectures.py`, `workflows.py`, `builders_manifest.json`;
`pytest tests/`._
