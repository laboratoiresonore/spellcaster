# Ecosystem digest — 2026-12-04

Every-48h cloud-side research + maintenance sweep. Baseline:
`origin/main` (sha `b7d82d1`). Branch: `claude/adoring-allen-tcsm62`.

## Delivery notes

- **PR backlog is unresolved and still growing.** This routine's own
  open PRs now span **#186 → #217** — ~32 ecosystem-digest PRs waiting
  on review on `main`. PR #217 (2026-12-02) proposed exactly the same
  T1 fixes this run re-applies, because none of them have landed. The
  stack is a known cadence issue flagged in every digest since
  2026-09-22; this run doesn't try to resolve it (that's a human call
  on which PR to merge), but surfaces it again under Follow-ups.
- **Routine health.** `tools/upgrade_research.py` is present and
  `--dry-run` executes cleanly after this run's edits: `4 proposals
  from 5 backends`, exit `0`.
- **Egress still proxy-walled.** The cloud sandbox's HTTPS proxy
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

`📣 Status — October 2026` on the hero banner. Today is 2026-12-04.
Bumped to `📣 Status — December 2026`. News/Focus/Next copy left as-is
(all still describes past-tense "landed" items that remain true today).

### T1-b `README.md` + `DEEP_DIVE.md`: tool count is 3 low

Both docs still advertise "75 AI tools", but the source of truth
(`builders_manifest.json` → `method_count: 78`, and `grep -c '^def
build_' plugins/gimp/comfyui-connector/spellcaster_core/workflows.py`
→ 78) says 78.

Updated:

- `README.md` — tagline `75 AI tools` → `78 AI tools`, six
  `DEEP_DIVE.md#all-75-tools` anchors → `#all-78-tools` (three image
  showcase links, one `POWERED BY` matrix link, one centered subhead,
  one body `All 75 tools →`), `→ 75 tools across 19 models` →
  `78 tools across 19 models`, and the GIMP-menu blurb (`75 tools
  across Filters > Spellcaster` → 78).
- `DEEP_DIVE.md` — TOC entry, `## All 75 Tools` header, and mermaid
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
for 8 fully-registered arches (`flux2dev`, `flux3klein`, `krea2`,
`qwen_image`, `minimax_h3`, `skyreels`, `longcat`, `aurasr`), so a
live `huggingface` or `civitai` backend run would **silently skip**
candidate research for them. Same exact bug class the 2026-10-16
digest already fixed once; the HF map has drifted again since the
last 8 `_reg()` additions.

Added mappings using plausible HF full-text search terms. Also bumped
the stale method-count claim in the module docstring from `75 as of
2026-10-16` → `78 as of 2026-12-04`.

Verification: `python tools/upgrade_research.py --dry-run` exits `0`,
same `4 proposals from 5 backends` output; coverage check (AST walk
of `architectures.py` ∩ `_HF_ARCH_QUERIES.keys()`) → **0 arches
unmapped**.

**Verification of T1-a through T1-e**

- `pytest tests/` — `57 passed in 7.51s`.
- `python tools/upgrade_research.py --dry-run` — exit `0`.
- `python tests/mirror_drift.py` — `OK: 32/32  DRIFT: 0`.
- `python tests/builders_manifest_drift.py` — `manifest fresh (78 methods)`.

## Tier 2 — model-integration candidates (need human VRAM/quality/risk call)

Sourced live via Hugging-Face MCP (`hf_fs ls hf://models/trending`,
`hub_repo_details`). All figures are HF snapshot at this digest's
time (2026-12-04). Most rows carry over from 2026-12-02; **bold
"NEW since 2026-12-02"** marks items that first surfaced in this
run's trending sweep.

| Model | Date | Replaces / adds | VRAM (fp16) | Risk | Tier | Integration notes |
|-------|------|-----------------|-------------|------|------|-------------------|
| **baidu/Unlimited-SVG** (**NEW since 2026-12-02**) | 2026-12-01 | NEW capability — text-to-SVG vector-art generation, no existing spellcaster arch covers this | ~7 GB fp16 (3.3B params, `deepseek_vl_v2`) | medium | 2 | 1732 likes / 20.1K downloads in the first 72h. MIT. **Not a diffusion model** — it's a transformers-based VLM that emits SVG XML directly, so it slots into the LLM-delegate path (`llm_delegate.py`) rather than the ComfyUI arch registry. Would land as a new `build_vector_svg_gen` method wired through LM Studio / Ollama (same load path as `zit`'s prompt enhancer). Opens a layer-friendly export story (vector output → GIMP paths) that no current builder offers. |
| **LumineResearch/Lumine2** (**NEW since 2026-12-02**) | 2026-12-02 | NEW arch — game-agent / keyboard-mouse multimodal | ~19 GB fp16 (9.6B params, Qwen3.5-9B base) | high | 2 | 322 likes / 1.2K downloads in the first 48h. apache-2.0. Multimodal agent for real-time game control (image-text-to-text). **Not an immediate spellcaster fit** — the current stack is image/video gen, not agent-control — but worth flagging because the Qwen3.5-9B base may be reusable as a general VLM prompt enhancer for the `qwen_image` arch. Decision: skip-for-now unless the operator wants to seed an agent-control lane. |
| **kandinskylab/Kandinsky-ImageSR-2.0** | 2026-12-02 | ALTERNATE image upscaler alongside `supir` / `aurasr` | ~8 GB fp16 (3.96B params) | low | 2 | **Up from 519 → 689 likes and 5.5K → 7.9K downloads since 2026-12-02** — still gaining traction. MIT. Diffusers pipeline (`KandinskyImageSRPipeline`), not `diffusion-single-file` → integration is more work than the Comfy-Org repackaged ones. Worth A/B-benching against SUPIR before committing fleet storage. Carried over from 2026-12-02. |
| **Comfy-Org/Wan-2.2** | 2026-11-18 | Weights upgrade for `_reg("wan", …)` | ~14 GB fp16 (14B params) | medium | 2 | **110.4M downloads / 1057 likes — still dominant open i2v**. apache-2.0, `diffusion-single-file` → drops straight into `ComfyUI/models/checkpoints/`. Spellcaster's `wan` arch already handles 2.1 / 2.2 shape; this is the fleet-side weight download, not a code change. Carried over from 2026-12-02. |
| **Comfy-Org/MiniMax-H3-Image** | 2026-11-23 | NEW task on existing `minimax_h3` arch (currently video-only) | ~11 GB fp16 | medium | 2 | 5.9M downloads / 539 likes. The image sibling to the already-registered video `minimax_h3`. Decision point for operator: (a) extend the existing `_reg("minimax_h3", …)` with image methods or (b) register a new `minimax_h3_image` arch (adds a 36th `_reg()` entry, cleaner typing). The sibling `Comfy-Org/MiniMax-H3` repo (113.8M downloads, 2747 likes) is the general-purpose variant worth looking at first. Carried over from 2026-12-02. |
| **Lightricks/LTX-2.5** | 2026-11-26 | Weights upgrade for `_reg("ltx", …)` | ~18 GB fp16 (22B params) | medium | 2 | **3.03M downloads / 14.0K likes** — dominant open t2v/i2v of the quarter. gated=auto on HF, so a fleet host needs `huggingface-cli login`. Direct Tier-3 download entry below. Carried over from 2026-12-02. |
| **Comfy-Org/RelayVSR** | 2026-11-11 | NEW video super-resolution builder (`build_video_upscale`) | ~3 GB | low | 2 | **541.9K downloads / 223 likes**. apache-2.0. Video SR, distinct from `supir` (image-only) and `aurasr` (image-only). Would slot into the `video_upscale` method name declared in `VIDEO_METHODS` but currently with no backing weights on the stub archs. Could land as a `_reg("relayvsr", …)` new arch OR as a method on an existing video arch — operator-call. Carried over from 2026-12-02. |
| **facebook/sam-3d-body-dinov3** | 2025-11-17 (updated Dec 2025) | NEW capability — 3D human-mesh recovery from a single image | ~3 GB (DINOv3 backbone) | medium | 2 | **102K downloads / 2337 likes** — up substantially since 2026-10-16's 8.4K. gated=manual, license=other (likely Meta research). Would land as a NEW builder family alongside `build_hunyuan_3d` (which does image-to-3d-object). Different task than Hunyuan3D's object mesh — human pose + body. Carried over from 2026-10-16. |
| **black-forest-labs/flux-3-image-klein** | 2026-11-19 | Fleet weights for `_reg("flux3klein", …)` (code already landed on main) | ~11 GB fp16 (5.5B params) | medium | 2 | 1181 likes / 281K downloads. gated on HF (license=other) — needs `huggingface-cli login` on the fleet. The arch is already `registered=True` in `architectures.py`; what's missing is the physical weights on `D:\LLM`. Direct Tier-3 download entry below. |

### Tier-2 non-model finding

- **SVG generation is a genuinely new capability lane.** Every prior
  spellcaster arch is raster. baidu/Unlimited-SVG's 1732 likes in
  72h signals a real appetite; the integration path (transformers
  VLM, not ComfyUI diffusion) is also genuinely different from
  everything already in `architectures.py`. Decision pending from
  operator: **new lane, or ignore?** If "new lane", the question is
  whether it goes through `llm_delegate.py` (prompts → SVG XML, same
  as Z-Image prompt enhancers) or through its own new subsystem.
  Keeping Tier-2 because it reshapes the subsystem, not just the
  arch table.

## Tier 3 — local action queue (fleet-only, sandbox can't reach)

Carries over still-open 2026-12-02 entries plus this run's new ones.
A local Hermes / operator process consumes this block mechanically.

```yaml
local_action_queue:
  # ─── New in 2026-12-04 ────────────────────────────────────────────

  - action: evaluate_svg_generator
    target_repo: baidu/Unlimited-SVG
    target_host: unknown
    reason: "Trending text-to-SVG VLM (1732 likes / 20.1K downloads in 72h), MIT. 3.3B params, transformers-based (deepseek_vl_v2) — loads through the LLM-delegate path, not ComfyUI. Opens a vector-art lane spellcaster currently has no equivalent for. First step: does it run usefully on the target quantization / VRAM tier? ~7 GB fp16; a GGUF Q4 is probably in the 2 GB range once the community ships one."
    command_hint: "huggingface-cli download baidu/Unlimited-SVG --local-dir D:\\LLM\\LM-Studio\\baidu\\Unlimited-SVG  # pull full fp16 weights, then benchmark through LM Studio or vLLM"
    risk: medium

  - action: download_kandinsky_imagesr
    target_repo: kandinskylab/Kandinsky-ImageSR-2.0
    target_host: unknown
    reason: "Image SR alternative to SUPIR / AuraSR, now at 689 likes / 7.9K downloads (up from 519 / 5.5K two days ago). MIT, 4B params, diffusers pipeline (KandinskyImageSRPipeline). Would need a new builder for the diffusers call path — not a drop-in weights swap. Benchmark against SUPIR before committing fleet storage."
    command_hint: "huggingface-cli download kandinskylab/Kandinsky-ImageSR-2.0 --local-dir D:\\LLM\\ComfyUI\\models\\upscale\\Kandinsky-ImageSR-2.0"
    risk: low

  # ─── Carried over from 2026-12-02 / 2026-11-30 / earlier ──────────

  - action: download_and_evaluate_model
    target_repo: black-forest-labs/flux-3-image-klein
    target_host: spark1
    reason: "Flux 3 Klein arch already registered as _reg('flux3klein', ...) in architectures.py but the fleet doesn't have the weights yet. 1181 likes / 281K downloads. gated=auto on HF (license=other); needs huggingface-cli login. Direct successor to the current flux2klein path — same loader shape, 4-step distill."
    command_hint: "huggingface-cli login  # once\nhuggingface-cli download black-forest-labs/flux-3-image-klein --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\flux-3-image-klein"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/Wan-2.2
    target_host: spark1
    reason: "Dominant open i2v weights, 110.4M downloads / 1057 likes. apache-2.0, diffusion-single-file — drops directly into ComfyUI/models/checkpoints/. Spellcaster's `wan` arch already handles 2.1 / 2.2; weights-only swap on the fleet. Base is Wan-AI/Wan2.2-Animate-14B so the animate path is included."
    command_hint: "huggingface-cli download Comfy-Org/Wan-2.2 --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\Wan-2.2"
    risk: low

  - action: download_and_evaluate_model
    target_repo: Lightricks/LTX-2.5
    target_host: unknown
    reason: "Dominant open t2v/i2v of the quarter — 3.03M downloads / 14K likes. gated=auto on HF; needs huggingface-cli login the cloud sandbox doesn't have. Drop-in for _reg('ltx', ...) weights."
    command_hint: "huggingface-cli login  # once, then:\nhuggingface-cli download Lightricks/LTX-2.5 --local-dir D:\\LLM\\ComfyUI\\models\\ltx\\LTX-2.5"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/MiniMax-H3-Image
    target_host: unknown
    reason: "Image sibling to the video minimax_h3 that's already registered. 5.9M downloads / 539 likes. Decision point before downloading: does it land on the existing _reg('minimax_h3', ...) or on a new _reg('minimax_h3_image', ...)? Both are plausible; see Tier-2 non-model finding above."
    command_hint: "huggingface-cli download Comfy-Org/MiniMax-H3-Image --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\MiniMax-H3-Image"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/RelayVSR
    target_host: unknown
    reason: "Video super-resolution, 541.9K downloads / 223 likes, apache-2.0. Distinct from supir (image-only) and aurasr (image-only) — would back the video_upscale method currently declared in VIDEO_METHODS but unbacked by weights. Operator-call on whether it lands as its own _reg('relayvsr', ...) or as a method on an existing video arch."
    command_hint: "huggingface-cli download Comfy-Org/RelayVSR --local-dir D:\\LLM\\ComfyUI\\models\\upscale_models\\RelayVSR"
    risk: low

  - action: evaluate_sam3d_adjunct
    target_repo: facebook/sam-3d-body-dinov3
    target_host: unknown
    reason: "SAM 3D for human-mesh / body pose from a single image, now at 102K downloads / 2337 likes (up 12x since 2026-10-16). gated=manual. Different task than Hunyuan3D (object mesh), so NOT a replacement; evaluate as a new builder family. Deciding point: human-mesh output format (SMPL-X vs GLB) vs. what spellcaster downstream tools consume."
    command_hint: "# gated=manual — fleet operator must approve the HF model terms once\nhuggingface-cli download facebook/sam-3d-body-dinov3 --local-dir D:\\LLM\\ComfyUI\\models\\sam-3d\\body"
    risk: medium

  - action: rerun_upgrade_research_from_lan
    target_repo: null
    target_host: unknown
    reason: "Cloud sandbox egress proxy denies HF + civitai direct CONNECT (403), so tools/upgrade_research.py's live backends fall back to skeleton mode. This run's T1-e now covers 35/35 arches in the HF arch-query map (was 27/35 on main), so when the tool runs from the LAN it will no longer silently skip the 8 newest arches."
    command_hint: "python tools/upgrade_research.py --backends huggingface,civitai,comfy_manager,local_index"
    risk: low

  - action: audit_retirable_weights
    target_repo: null
    target_host: unknown
    reason: "If LTX-2.5 replaces LTX-2.3 and Flux-3-Klein replaces Flux-2-Klein, the older weights on D:\\LLM should be flagged for retirement. Mechanical audit: compare architectures.py registered=True set against ComfyUI/models/*. The 2026-11-16 digest proposed drafting tools/audit_disk_vs_registry.py for this; still not written. A ~100-line Tier-1 candidate for a future digest."
    command_hint: "python tools/audit_disk_vs_registry.py  # tool does not yet exist; draft for a future Tier-1."
    risk: low
```

## Follow-ups filed as future Tier-1 candidates

Items observed but not fixed in this run — scope-larger-than-safe or
needing the operator's read first.

1. **PR backlog #186–#217 is the primary cadence blocker.** This run
   re-applies the same T1 drift fixes as PR #217 because that PR
   hasn't merged. 32 open PRs from this routine are now stacked on
   `main`. The cadence will keep producing them every 48h unless one
   of three things happens: (a) somebody reviews and merges the
   stack, (b) the scheduler is paused, or (c) this routine starts
   detecting that its own prior PR is still open and short-circuits
   to only the new findings for that run. (c) is tempting but tricky
   — correctness depends on reliably mapping branch→PR and reading
   PR state from the sandbox. **Explicit ask: merge one or pause the
   cadence.**

2. **`tools/audit_disk_vs_registry.py` is still a Tier-3 TODO.** Named
   in every digest since 2026-10-16 but has never been written. A
   ~100-line Tier-1 candidate: AST-walk `architectures.py` for
   `registered=True`, enumerate `ComfyUI/models/*` candidates, print
   paths matching stale / superseded weights. Can't be built from the
   sandbox because it needs to walk a real fleet FS, but the script
   itself can be written here and shipped unexecuted.

3. **Transport fallback for `tools/upgrade_research.py`.** Still the
   same gap flagged since 2026-09-22 — the tool's HF and civitai
   backends use `urllib`, which the cloud proxy 403s. Teaching the
   `huggingface` backend to prefer an MCP transport when one is
   available would let *this* routine run the ranked backend from
   the cloud instead of the skeleton one. Doable but it broadens the
   tool's dependency surface; not shipped here.

4. **MiniMax-H3 image vs video arch call.** Flagged in 2026-12-02 and
   still open. The cleanest resolution is a new `minimax_h3_image`
   `_reg()` entry keeping the existing video `minimax_h3` untouched,
   but this touches arch registry shape (not docstrings), so it stays
   Tier-2 pending operator read.

5. **SVG generation lane (baidu/Unlimited-SVG).** New since this run.
   A yes/no on whether spellcaster grows a vector-art capability
   belongs with the operator, not this routine — flagged under
   Tier-2 non-model finding and action-queued for evaluation under
   Tier-3.

---

_This digest was produced automatically by the `Ecosystem Research
Digest` scheduled task. Sources: HF MCP `hf_fs`, `hub_repo_details`;
local `tools/upgrade_research.py --dry-run`; AST scans of
`architectures.py`, `workflows.py`, `builders_manifest.json`;
`pytest tests/`._
