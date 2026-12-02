# Ecosystem digest — 2026-12-02

Every-48h cloud-side research + maintenance sweep. Baseline:
`origin/main` (sha `b7d82d1`). Branch: `claude/adoring-allen-mjc6fi`.

## Delivery notes

- **PR backlog is still unresolved and still growing.** This routine's
  own open PRs now span **#186 → #216** — ~30 ecosystem-digest PRs
  waiting on review on `main`. The 2026-09-22 digest already flagged
  the backlog at ten; it has tripled since. Nothing in this run
  changes that — but the digest exists to leave real evidence of the
  problem rather than silently stack a 31st PR. See the Follow-ups
  section for the explicit "merge-one-or-pause-the-cadence" ask.
- **Routine health.** `tools/upgrade_research.py` is still present and
  `--dry-run` executes cleanly after this run's edits (`4 proposals
  from 5 backends`, exit `0`). No skeleton draft needed.
- **Egress still proxy-walled.** The cloud sandbox's HTTPS proxy still
  denies direct CONNECT to `huggingface.co` / `civitai.com`, so the
  live `backend_huggingface` / `backend_civitai` paths of
  `tools/upgrade_research.py` still return nothing from here;
  Hugging-Face MCP (`hf_fs`, `hub_repo_details`) is the live path from
  the cloud this run uses. ~4 MCP calls spent of the ~25 soft budget.
- **Gmail / Google-Drive MCP** — not called this run; the digest is
  delivered as the PR itself.
- **Leak-check CI** — no new patterns added by this run; any red
  state on the resulting PR would be inherited from `main`, not
  caused here.

## Tier 1 — fixes applied in this commit

Every finding here is a **safe, mechanical, in-repo change** whose fix
is in this branch and whose regression suite passes (`pytest tests/` →
57/57; `python tests/mirror_drift.py` → `OK: 32/32  DRIFT: 0`;
`python tests/builders_manifest_drift.py` → `manifest fresh (78
methods)`).

### T1-a `README.md`: front-page status is two months stale

`📣 Status — October 2026` on the hero banner. Today is 2026-12-02.
Bumped to `📣 Status — December 2026`. News/Focus/Next copy left as-is
(all still describes past-tense "landed" items that remain true today).

### T1-b `README.md` + `DEEP_DIVE.md`: tool count is 3 low

Both docs still advertise "75 AI tools", but the source of truth
(`builders_manifest.json` → `method_count: 78`, and `grep -c '^def
build_' plugins/gimp/comfyui-connector/spellcaster_core/workflows.py`
→ 78) says 78.

Updated:

- `README.md` — tagline `75 AI tools` → `78 AI tools`, five
  `DEEP_DIVE.md#all-75-tools` anchors → `#all-78-tools`,
  `→ 75 tools across 19 models` → `78 tools across 19 models`,
  GIMP-menu blurb (`75 tools across Filters > Spellcaster` → 78),
  and the `All 75 tools →` body link.
- `DEEP_DIVE.md` — TOC entry, `## All 75 Tools` header, mermaid
  `GIMP 3<br/>75 tools` node — all → 78.

Preserved the FAQ joke line `ComfyUI-GIMP-Middleware-With-69-Tools-…`
untouched (historical inside gag, not a count claim).

### T1-c `DEEP_DIVE.md` mermaid: arch registry count is 8 low

Mermaid claims `architectures.py<br/>27 arch registry` but AST count
of `_reg(...)` calls on today's HEAD is **35** (29 fully-registered +
6 stubs). The 2026-10-16 digest took it from 22 → 27; eight new arches
have landed since. Bumped `27 arch registry` → `35 arch registry` in
the mermaid diagram.

### T1-d `architectures.py` SUPPORTED ARCHITECTURES docstring: stale date + missing 8 arches

Both copies of `architectures.py`
(`comfyui-spellcaster/spellcaster_core/` and
`plugins/gimp/comfyui-connector/spellcaster_core/`) carried the
module-level `SUPPORTED ARCHITECTURES (as of October 2026):` block
listing 21 fully-registered arches; the registry on disk now has 29
fully-registered. The missing 8 (`flux2dev`, `flux3klein`, `krea2`,
`qwen_image`, `minimax_h3`, `skyreels`, `longcat`, `aurasr`) were all
added to the `_reg()` set since the last docstring refresh. Mirror-
drift stays byte-identical: identical edit applied to both copies,
`python tests/mirror_drift.py` → `OK: 32/32  DRIFT: 0`.

Bumped header to `(as of December 2026):` and extended each of the
three sections (Image +5, Video +3, Other +1) under the same schema.
Stub list unchanged (still `sd3`, `sd3_turbo`, `hunyuan_dit`,
`pixart`, `auraflow`, `kolors`).

### T1-e `tools/upgrade_research.py`: HF arch-query map is missing 8 arches

`_HF_ARCH_QUERIES` had entries for 27 arches but the registry now has
35. That means `_hf_query_for_method(build_<arch>_*)` returned `None`
for 8 fully-registered arches, so a live `huggingface` or `civitai`
backend run would **silently skip** candidate research for them. Same
exact bug class the 2026-10-16 digest already fixed once; the HF map
has drifted again since the last 8 `_reg()` additions.

Added mappings for: `flux2dev`, `flux3klein`, `krea2`, `qwen_image`,
`minimax_h3`, `skyreels`, `longcat`, `aurasr`. All eight use plausible
HF full-text search terms (see file for exact list); the terms will
need tuning once civitai/HF return real weights for the newest ones,
but the map having the key at all is the gate — missing keys == silent
skip.

Also bumped the stale method-count claim in the module docstring from
`75 as of 2026-10-16` → `78 as of 2026-12-02`.

Verification: `python tools/upgrade_research.py --dry-run` exits `0`,
same `4 proposals from 5 backends` output; coverage check (AST walk
of `architectures.py` ∩ `_HF_ARCH_QUERIES.keys()`) → **0 arches
unmapped**.

**Verification of T1-a through T1-e**

- `pytest tests/` — `57 passed in 7.61s`.
- `python tools/upgrade_research.py --dry-run` — exit `0`.
- `python tests/mirror_drift.py` — `OK: 32/32  DRIFT: 0`.
- `python tests/builders_manifest_drift.py` — `manifest fresh (78 methods)`.

## Tier 2 — model-integration candidates (need human VRAM/quality/risk call)

Sourced live via Hugging-Face MCP (`hf_fs ls hf://models/trending`,
`hub_repo_details`, targeted searches). All figures are HF snapshot
at this digest's time (2026-12-02).

| Model | Date | Replaces / adds | VRAM (fp16) | Risk | Tier | Integration notes |
|-------|------|-----------------|-------------|------|------|-------------------|
| **Comfy-Org/Wan-2.2** | 2026-11-18 | Weights upgrade for `_reg("wan", …)` | ~14 GB fp16 (14B params) | medium | 2 | **109.8M downloads / 1047 likes — dominant open i2v**. apache-2.0, `diffusion-single-file` → drops straight into `ComfyUI/models/checkpoints/`. Spellcaster's `wan` arch already handles 2.1 / 2.2 shape (per the 2026-10-16 arch-query broadening); this is the fleet-side weight download, not a code change. Base is `Wan-AI/Wan2.2-Animate-14B` so the animate path is included. |
| **Comfy-Org/MiniMax-H3-Image** | 2026-11-23 | NEW task on existing `minimax_h3` arch (currently video-only) | ~11 GB fp16 | medium | 2 | 5.7M downloads / 534 likes. The image sibling to the already-registered video `minimax_h3`. Decision point for operator: (a) extend the existing `_reg("minimax_h3", …)` with image methods (clean, but hybrids are rare) or (b) register a new `minimax_h3_image` arch (adds a 36th `_reg()` entry, cleaner typing). The sibling `Comfy-Org/MiniMax-H3` repo (32M downloads, 2701 likes) is the general-purpose variant worth looking at first. |
| **Comfy-Org/SeedVR2** | 2026-11-29 | Weights upgrade for `_reg("seedvr", …)` | ~6 GB fp16 (3B params) | low | 2 | 2.7M downloads / 180 likes, apache-2.0. Base `ByteDance-Seed/SeedVR2-3B`. `build_seedv2r` method name already matches the 2.x shape; this is a weights-only swap on the fleet, no code expected. |
| **Lightricks/LTX-2.5** | 2026-11-26 | Weights upgrade for `_reg("ltx", …)` | ~18 GB fp16 (22B params) | medium | 2 | **3.06M downloads / 13.7K likes** — dominant open t2v/i2v of the quarter. gated=auto on HF, so a fleet host needs `huggingface-cli login`. Direct Tier-3 download entry below. `Lightricks/LTX-2.5-Diffusers` (37.9K downloads) is the Diffusers sibling for non-Comfy pipelines. |
| **Comfy-Org/LongCat-Video-Avatar** | 2026-11-18 | Adds avatar/portrait-animate method to existing `longcat` arch | ~5 GB fp16 (adapter on top of LongCat base) | low | 2 | 53.5K downloads / 28 likes, MIT. Base `meituan-longcat/LongCat-Video-Avatar-1.6`. Would land as a new `build_longcat_avatar` method with `_reg("longcat", …)` unchanged — adapter weights-only, no arch-shape change. Pairs well with the `wan_animate` family already in `WAN_EXTRA_METHODS`. |
| **Comfy-Org/RelayVSR** | 2026-11-11 | NEW video super-resolution builder (`build_video_upscale`) | ~3 GB | low | 2 | 517.5K downloads / 218 likes, apache-2.0. Video SR, distinct from `supir` (image-only) and `aurasr` (image-only). Would slot into the `video_upscale` method name declared in `VIDEO_METHODS` but currently with no backing weights on the stub archs. Could land as a `_reg("relayvsr", …)` new arch OR as a method on an existing video arch — operator-call. |
| **kandinskylab/Kandinsky-ImageSR-2.0** | 2026-12-02 | ALTERNATE image upscaler alongside `supir` / `aurasr` | ~4 GB fp16 (3.96B params) | low | 2 | 5.5K downloads / 519 likes — fresh today, strong like-to-download ratio (90x). MIT. Diffusers pipeline (`KandinskyImageSRPipeline`), not `diffusion-single-file` → integration is more work than the Comfy-Org repackaged ones. Worth A/B-benching against SUPIR before committing fleet storage. |
| **nvidia/Nemotron-Labs-Image-30B-A3B** | 2026-12-01 | NEW very-large text-to-image arch | ~60 GB fp16 (30B params) | high | 2 | 413 likes / 3.5K downloads — brand new. NVIDIA-hosted, license unclear from overview alone. VRAM budget puts this out of the 12-16 GB tier that spellcaster targets; flagging for visibility but likely **not** a fit for the fleet without aggressive quantization (fp8 ~30 GB, Q4 ~15 GB would be in tier). Watch the community for a GGUF before committing to the integration. |

### Tier-2 non-model finding

- **Deciding tier-2 story on MiniMax-H3 (image vs video).** `minimax_h3`
  was registered as a video arch — the Comfy-Org repo set now shows
  the image sibling has 5.7M downloads and the general-purpose repo
  has 32M. The cleanest resolution is probably **a `minimax_h3_image`
  new arch** registration, keeping the existing `minimax_h3`
  video-only. Flagging rather than fixing because it touches
  `architectures.py` registry shape, not just docstrings, and that's
  intentionally outside the Tier-1 line this routine draws.

## Tier 3 — local action queue (fleet-only, sandbox can't reach)

Carries over still-open 2026-10-16 entries that have not been reported
as actioned, plus this run's new ones. A local Hermes / operator
process consumes this block mechanically.

```yaml
local_action_queue:
  # ─── New in 2026-12-02 ────────────────────────────────────────────

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/Wan-2.2
    target_host: spark1
    reason: "Wan-2.2 Animate-14B repack for ComfyUI. 109.8M downloads / 1047 likes — dominant open i2v. apache-2.0, diffusion-single-file → drops into ComfyUI/models/checkpoints/. Spellcaster's wan arch already matches 2.2 shape (per 2026-10-16 arch-query broadening), so this is weights-only on the fleet, no code change."
    command_hint: "huggingface-cli download Comfy-Org/Wan-2.2 --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\Wan-2.2"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/SeedVR2
    target_host: spark1
    reason: "SeedVR2-3B weights upgrade for the existing _reg('seedvr', ...) registration. 2.7M downloads / 180 likes. apache-2.0. build_seedv2r method name already matches the 2.x shape — weights-only swap expected."
    command_hint: "huggingface-cli download Comfy-Org/SeedVR2 --local-dir D:\\LLM\\ComfyUI\\models\\seedvr\\SeedVR2"
    risk: low

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/MiniMax-H3-Image
    target_host: spark2
    reason: "Image sibling to the already-registered minimax_h3 video arch. 5.7M downloads / 534 likes, diffusion-single-file. BEFORE downloading, operator needs to make the arch-registration call (see Tier-2 non-model finding) — which filename lands where depends on whether this becomes a minimax_h3 method or a new minimax_h3_image arch."
    command_hint: "huggingface-cli download Comfy-Org/MiniMax-H3-Image --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\MiniMax-H3-Image"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/MiniMax-H3
    target_host: spark2
    reason: "General-purpose MiniMax-H3 (not image-only). 32M downloads / 2701 likes — massive reach. Decide whether this is the right base for the image arch vs the -Image-suffixed sibling. One of the two pays rent; probably not both."
    command_hint: "huggingface-cli download Comfy-Org/MiniMax-H3 --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\MiniMax-H3"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/LongCat-Video-Avatar
    target_host: spark1
    reason: "Avatar/portrait-animate adapter on the existing longcat arch. 53.5K downloads / 28 likes, MIT. Depends on longcat base weights (previous Tier-3?); adapter only, no new base download."
    command_hint: "huggingface-cli download Comfy-Org/LongCat-Video-Avatar --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\LongCat-Video-Avatar"
    risk: low

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/RelayVSR
    target_host: spark1
    reason: "Video super-resolution, 517.5K downloads / 218 likes, apache-2.0. Distinct from supir/aurasr (both image-only). Would let VIDEO_METHODS.video_upscale actually point at weights on a video arch instead of staying stub."
    command_hint: "huggingface-cli download Comfy-Org/RelayVSR --local-dir D:\\LLM\\ComfyUI\\models\\upscale\\RelayVSR"
    risk: low

  - action: download_and_evaluate_model
    target_repo: kandinskylab/Kandinsky-ImageSR-2.0
    target_host: spark2
    reason: "Image super-resolution, 3.96B params, MIT. 519 likes / 5.5K downloads — brand-new (2026-12-02) with unusual like-to-download ratio. Diffusers pipeline (not diffusion-single-file), so integration is more work than Comfy-Org repackages. Bench against SUPIR before committing storage."
    command_hint: "huggingface-cli download kandinskylab/Kandinsky-ImageSR-2.0 --local-dir D:\\LLM\\ComfyUI\\models\\kandinsky\\ImageSR-2.0"
    risk: low

  # ─── Carried over from 2026-10-16 (still open, re-filing) ─────────

  - action: download_and_evaluate_model
    target_repo: Lightricks/LTX-2.5
    target_host: unknown
    reason: "Direct upgrade path for _reg('ltx', ...). Still gated=auto on HF; needs huggingface-cli login the sandbox doesn't have. As of today: 3.06M downloads / 13.7K likes, confirmed dominant open-source i2v. Previous digest filed this; still not actioned."
    command_hint: "huggingface-cli login  # once, then:\nhuggingface-cli download Lightricks/LTX-2.5 --local-dir D:\\LLM\\ComfyUI\\models\\ltx\\LTX-2.5"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: black-forest-labs/flux-3-image-klein-comfy
    target_host: spark1
    reason: "Flux 3 Klein direct successor to the current _reg('flux2klein', ...). Gated=auto on HF — needs huggingface-cli login on the fleet host once. _reg('flux3klein', ...) has since landed in architectures.py so the arch slot is ready; only weights missing on the fleet."
    command_hint: "huggingface-cli login  # once\nhuggingface-cli download black-forest-labs/flux-3-image-klein-comfy --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\flux-3-image-klein"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/hunyuan3D_2.1_repackaged
    target_host: spark1
    reason: "Drop-in for existing _reg('hunyuan_3d', ...); current build_hunyuan_3d points at 2.0-shape weights. Carried from 2026-10-16."
    command_hint: "huggingface-cli download Comfy-Org/hunyuan3D_2.1_repackaged --local-dir D:\\LLM\\ComfyUI\\models\\hunyuan3d\\2.1"
    risk: medium

  - action: rerun_upgrade_research_from_lan
    target_repo: null
    target_host: unknown
    reason: "Cloud sandbox egress proxy denies HF + civitai direct CONNECT (403), so tools/upgrade_research.py's live backends fall back to skeleton mode. This run's T1-e now gives the HF arch-query map 8 more arches to probe when the tool DOES run from the LAN. Re-running from LAN would exercise the extended query set end-to-end."
    command_hint: "python tools/upgrade_research.py --backends huggingface,civitai,comfy_manager,local_index"
    risk: low

  - action: audit_retirable_weights
    target_repo: null
    target_host: unknown
    reason: "If LTX-2.5 replaces LTXV-2.3, Wan-2.2 replaces Wan-2.1, SeedVR2 replaces SeedVR 1.x, and Flux-3-Klein replaces Flux-2-Klein, older weights on D:\\LLM should be flagged for retirement. tools/audit_disk_vs_registry.py is still a named-but-not-written future helper."
    command_hint: "python tools/audit_disk_vs_registry.py  # tool does not yet exist; drafting it is a candidate for a future digest's Tier-1."
    risk: low
```

## Follow-ups filed as future Tier-1 candidates

Items observed but not fixed in this run — scope-larger-than-safe or
needing the operator's read first.

1. **The 30-digest PR backlog.** This is now the elephant. #186 → #216
   are all open and all produced by this same cadence. The 2026-09-22
   digest flagged ten open PRs as a cadence-vs-review-throughput
   problem; two months and ~20 more PRs later nothing has changed on
   the review side. **Concrete ask:** the operator should either merge
   one representative digest (whichever most-recent one has the
   smallest diff to review — probably one of #212/#213/#214) and
   close the rest with a note that the cadence is lossy, or explicitly
   pause this routine (comment-disable the scheduler trigger). Letting
   30 ecosystem-digest PRs rot indefinitely drags on the bulk-review
   value of `gh pr list`.

2. **`tools/audit_disk_vs_registry.py` is still a Tier-3 TODO.** Still
   named in prior Tier-3 queues but has never been written. If any of
   the next wave of fleet downloads land (Wan-2.2, LTX-2.5, SeedVR2,
   MiniMax-H3-x, Flux-3-Klein), the retirable-weights question lives
   behind this tool. Writing it is a ~100-line Tier-1 candidate for a
   future digest: read `architectures.py` + walk `ComfyUI/models/*`,
   print paths matching `registered=True` arches that have more than
   one weights candidate on disk.

3. **Transport fallback for `tools/upgrade_research.py`.** Same gap as
   2026-10-16 flagged — the tool's HF and civitai backends use
   `urllib`, which the cloud proxy 403s. Teaching the `huggingface`
   backend to prefer an MCP transport when one is available would let
   *this* routine run the ranked backend from the cloud instead of
   the skeleton one. Doable but it broadens the tool's dependency
   surface (would need an MCP client in-process or a sidecar), so not
   shipped here.

4. **MiniMax-H3 image/video arch split.** See the Tier-2 non-model
   finding. The `_reg("minimax_h3", …)` slot currently points at the
   video side only; the image sibling is now available and
   substantially more downloaded than the video. Clean fix is
   `_reg("minimax_h3_image", …)` as a new arch, keeping existing
   `minimax_h3` video-only. Not shipped here because it touches
   `ArchConfig` fields (loader/sampler/CFG for the image variant) that
   deserve the operator's read, not a drift sweep.

5. **Carry-forwards from 2026-10-16.** The `flux2klein` → `flux3klein`
   migration path, `fetch_metadata.py` TLS flag, and the follow-up
   on extending the file-exclusion set to `_dev_docs/` / `_audit/` /
   `.githooks/` all stay as filed in the 2026-10-16 digest. None are
   newly actionable this run.

---

_This digest was produced automatically by the `Ecosystem Research
Digest` scheduled task. Sources: HF MCP `hub_repo_details`, `hf_fs`
(ls + search); local `tools/upgrade_research.py --dry-run`; AST scans
of `architectures.py`, `workflows.py`, `builders_manifest.json`;
`pytest tests/`; `tests/mirror_drift.py`;
`tests/builders_manifest_drift.py`._
