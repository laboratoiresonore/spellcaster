# Ecosystem digest — 2026-12-22

Every-48h cloud-side research + maintenance sweep. Baseline:
`origin/main` (sha `b7d82d1`). Branch: `claude/adoring-allen-ik1aje`.

## Delivery notes

- **Previous digest** (`2026-10-16`) is merged on main — this run starts
  on a clean baseline.
- **Routine health.** `tools/upgrade_research.py` present and
  `--dry-run` executes cleanly (`4 proposals from 5 backends`,
  `78 methods in scope`). No skeleton draft needed this run.
- **Egress still proxy-walled.** The cloud sandbox's HTTPS proxy still
  denies direct CONNECT to `huggingface.co` / `civitai.com`, so the
  live `backend_huggingface` / `backend_civitai` paths of
  `tools/upgrade_research.py` return skeleton candidates from here;
  Hugging-Face MCP (`hf_fs`, `hub_repo_details`) is the live path
  this run uses. ~12 MCP calls spent of the ~25 soft budget.
- **Gmail / Google-Drive MCP** — not called this run; the digest is
  delivered as the PR itself.
- **Leak-check CI** — scanned current tracked tree against
  `.githooks/leak-patterns` (excluding `_dev_docs/`, `_audit/`,
  `.githooks/`, `antenna.RETIRED*`, `research/`, `archival/`);
  **clean**, no matches.

## Tier 1 — fixes applied in this commit

Every finding here is a **safe, mechanical, in-repo change** whose fix
is in this branch and whose regression suite passes (`pytest tests/`
→ 57/57, `mirror_drift.py` → 32/32 byte-identical, 
`builders_manifest_drift.py` → `manifest fresh (78 methods)`).

### T1-a `README.md`: front-page status is two months stale

`📣 Status — October 2026` on the hero banner (`README.md:46`).
Today is 2026-12-22. Bumped to `📣 Status — December 2026`. News /
Focus / Next copy left as-is — every item in those cells still
describes past-tense "landed" work that remains true today
(self-healing installer, LM Studio prompt-enhancement, bearer-token
auth, 6-surface mirror sync).

### T1-b `architectures.py` docstring: 8 archs landed since the October stamp

Both copies of `architectures.py`
(`comfyui-spellcaster/spellcaster_core/` and
`plugins/gimp/comfyui-connector/spellcaster_core/`) carried
`SUPPORTED ARCHITECTURES (as of October 2026):` listing 21
fully-registered entries. The registry on disk is now 35 `_reg()`
entries, 29 fully-registered + 6 stubs. Eight registered arches were
never mentioned in the docstring:

- Image: `flux2dev`, `flux3klein`, `krea2`, `qwen_image`
- Video: `minimax_h3`, `skyreels`, `longcat`
- Other: `aurasr`

All eight have `registered=True` on disk (`krea2`, `qwen_image`,
`flux3klein`, `flux2dev` use the default; the video / other entries
pass it explicitly). Docstring is docstring-only; the registry itself
remains source of truth.

Bumped header to `(as of December 2026):` and added the eight entries
in their existing section layout (Image / Video / Other +
unchanged stubs list).

Verification: `python tests/mirror_drift.py` → `OK: 32/32  DRIFT: 0`
(identical edit applied to both copies).

### T1-c `tools/upgrade_research.py`: `_HF_ARCH_QUERIES` missing those same 8 archs

Same bug-class as 2026-10-16's T1-c. `_HF_ARCH_QUERIES` in
`tools/upgrade_research.py:238` had 27 entries while the registry
has 35, so `_hf_query_for_method(build_<arch>_*)` returned `None`
for 8 fully-registered archs — a live `huggingface` or `civitai`
backend run would **silently skip** candidate research for them.

Added mappings for `flux2dev`, `flux3klein`, `krea2`, `qwen_image`,
`minimax_h3`, `skyreels`, `longcat`, `aurasr`.

Also bumped the stale method-count claim in the module docstring
from `75 as of 2026-10-16` → `78 as of 2026-12-22` (confirmed via
`tools/build_builders_manifest.py` → `manifest fresh (78 methods)`
and `python tools/upgrade_research.py --dry-run` → `Methods in
scope: 78`).

Verification: `python tools/upgrade_research.py --dry-run` still
exits `0`, same `4 proposals from 5 backends` shape;
`pytest tests/` → `57 passed`.

**Verification of T1-a through T1-c**

- `pytest tests/` — `57 passed in 6.98s`.
- `python tools/upgrade_research.py --dry-run` — exit `0`,
  `4 proposals from 5 backends`, `Methods in scope: 78`.
- `python tests/mirror_drift.py` — `OK: 32/32   DRIFT: 0`.
- `python tests/builders_manifest_drift.py` — `manifest fresh
  (78 methods)`.

## Tier 2 — model-integration candidates (need human VRAM/quality/risk call)

Sourced via Hugging-Face MCP (`hf_fs ls hf://models/trending`,
`search --tag text-to-image|image-to-video|image-to-3d`,
`hub_repo_details`). Numbers below are the HF report at the time of
this digest (2026-12-22).

| Model | Date | Replaces / adds | VRAM (fp16) | Risk | Tier | Integration notes |
|-------|------|-----------------|-------------|------|------|-------------------|
| **ideogram-ai/Ideogram-4.6-dev-Comfy** (+ `-dev` base) | 2026-12-09 | NEW `ideogram` arch — not yet in registry | ~10 GB (Flux-shape) | medium | 2 | 1,558 + 1,483 likes / 530K + 11K downloads in two weeks. Library `diffusion-single-file` + tag `comfyui` → drops into `ComfyUI/models/checkpoints/`. Gated=auto on HF, needs `huggingface-cli login` on fleet. `linoyts/Ideogram-4.6-dev-DMD2-2steps` (29 likes, 5.9K downloads) is a 2-step distill — pair the `_reg("ideogram", …)` landing with sampler config for both full and DMD2 shapes. |
| **apple/FLiTo** | 2026-12-21 | NEW capability — single-image → 3D Gaussian Splatting | ~3-4 GB (MLX, ml-flito library) | medium | 2 | 819 likes / 68K downloads in <48 h. `license: apple-amlr` — review before fleet download. Trained on `allenai/objaverse` + `-xl`. Different output format than `hunyuan_3d` (Gaussian splats vs textured mesh); 8 live demo Spaces. Decision point: new `flito` arch or extension of the `hunyuan_3d` builder family? |
| **microsoft/TRELLIS.2-4B** | 2025-12-27 (updated) | Direct comparator / replacement for `_reg("hunyuan_3d", …)` | ~8 GB fp16 (4B params) | medium | 2 | **15.7M downloads / 1,693 likes** — currently the dominant open image-to-3D model. 100+ demo Spaces including `prithivMLmods/TRELLIS.2-Text-to-3D`, `UniLat3D/Supra-Tex`. MIT license (vs Hunyuan3D's non-commercial). If the operator wants to retire the Hunyuan3D-2.0 that `build_hunyuan_3d` currently points at, TRELLIS.2 is the cleanest switch. Would land as `_reg("trellis2", …)` or as a swap on the `hunyuan_3d` registration, depending on whether both pipelines stay around. |
| **MiniMaxAI/MiniMax-H3-Image** | 2026-11-16 | Image companion to the already-registered `minimax_h3` video arch | ~10 GB (Qwen3VL + MiniMax VAE) | medium | 2 | 1,679 likes / **2.0M downloads** (updated from 984K in October). base_model: `MiniMaxAI/MiniMax-H3`, so the CLIP + VAE pipeline is the same shape as the video arch — would land as a NEW `minimax_h3_image` registration with `supported_methods=IMAGE_METHODS` reusing the existing CLIP / VAE loaders from the video entry. 100+ demo Spaces including character-swap and pose-transfer variants. |
| **Lightricks/LTX-2.5** | 2026-11-26 | Direct version bump for `_reg("ltx", …)` | ~22 GB fp16 (diffusion-single-file) | medium | 2 | **16,771 likes / 11.3M downloads** — explosive adoption since the October digest (8K / 1.9M → 16.7K / 11.3M in two months). `gated=auto`; needs HF login on the fleet. Supports a wider task fan-out than the existing `build_ltx_*` family (`audio-to-video`, `text-to-audio-video`, `image-to-audio-video` — all new task tags from the repo card). 100+ live Spaces; the arxiv paper (`2601.03233`) is the canonical reference. |
| **black-forest-labs/flux-3-image-klein-comfy** | 2026-11-19 | Weights drop for the already-registered `flux3klein` arch | ~11 GB fp16 (diffusion-single-file) | medium | 2 | **5,526 likes / 2.6M downloads** (up from 352 likes in October — >15× adoption). `diffusion-single-file` → `ComfyUI/models/checkpoints/`. Gated=auto. The `_reg("flux3klein", …)` registration already exists on disk (`architectures.py:813`, Qwen3VL-4B + Flux2 VAE, CFG 1.0, 8-16 steps) so this is **weights-only**, no code changes — the fleet just needs the download. |
| **facebook/sam3.1** | 2026-03-26 | Version-swap for the `SAM3Segment` ComfyUI node already consumed by `build_sam3_segment` | ~2 GB (sam3_video arch, ViT-L) | low | 2 | **1.1M downloads / 2,015 likes** — up from 90.9K / 1,091 in October (>10× adoption). The `sam3_video` arch tag on the repo card confirms the 3.1 checkpoint speaks the same loader protocol. Still needs operator verification that the installed SAM3Segment ComfyUI node accepts 3.1-shape weights at the Comfy model-dir path. |
| **Comfy-Org/Wan-2.2** | 2026-11-18 | Current canonical weights for `_reg("wan", …)` | ~14 GB | low | 2 | 1,120 likes / **18.9M downloads** — overwhelmingly the baseline for the `wan` arch. `_HF_ARCH_QUERIES["wan"]` already matches (`["wan-2.1", "wan2-i2v", "wan2.2"]`). If the fleet is still on an older Wan 2.1 snapshot, this is the weights-only refresh. |
| **Wan-AI/Wan2.2-I2V-A14B** | 2025-08-07 (base) | Larger A14B variant of Wan 2.2 | ~24 GB | medium | 2 | 1,029 likes / 10K downloads. The 14B-parameter variant where the 5B (standard) version isn't enough; decision point is strictly VRAM budget per fleet host. |

### Tier-2 non-model finding

- **`flux3klein` is registered without weights on the fleet.** This
  run's research turned up `black-forest-labs/flux-3-image-klein-comfy`
  at 2.6M downloads / 5,526 likes, but there is no corresponding
  download entry open in the local-action queue from after October
  — so the arch ships in-code but likely cannot be invoked on any
  Spark yet. Filed as a new Tier-3 entry below.

## Tier 3 — local action queue (fleet-only, sandbox can't reach)

Carries over still-open 2026-10-16 entries that haven't been reported
as actioned, plus this run's new ones. A local Hermes / operator
process consumes this block mechanically.

```yaml
local_action_queue:
  # ─── New in 2026-12-22 ────────────────────────────────────────────

  - action: download_model_weights
    target_repo: black-forest-labs/flux-3-image-klein-comfy
    target_host: spark1
    reason: "flux3klein is registered in architectures.py (line 813) but no corresponding weights download appears to have been reported as applied on the fleet since the arch landed. 2.6M HF downloads / 5,526 likes (up from 352 in Oct) confirms this is the community-canonical snapshot. Gated=auto — needs huggingface-cli login once."
    command_hint: "huggingface-cli login  # once\nhuggingface-cli download black-forest-labs/flux-3-image-klein-comfy --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\flux-3-image-klein"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: microsoft/TRELLIS.2-4B
    target_host: spark1
    reason: "Dominant open image-to-3D model at 15.7M downloads / 1,693 likes, MIT-licensed. Direct comparator for the current hunyuan_3d registration. Not a blind swap — decision point is whether to run both _reg('hunyuan_3d', ...) and a new _reg('trellis2', ...), or retire Hunyuan3D-2.0 entirely."
    command_hint: "huggingface-cli download microsoft/TRELLIS.2-4B --local-dir D:\\LLM\\ComfyUI\\models\\trellis2\\TRELLIS.2-4B"
    risk: medium

  - action: evaluate_new_arch
    target_repo: ideogram-ai/Ideogram-4.6-dev-Comfy
    target_host: spark1
    reason: "1,558 likes / 530K downloads in the first two weeks post-release. No _reg('ideogram', ...) registration exists on disk. `diffusion-single-file` + `comfyui` tags → drops into checkpoints/. Gated=auto. Pair with linoyts/Ideogram-4.6-dev-DMD2-2steps for the 2-step distill sampler lane."
    command_hint: "huggingface-cli login  # once\nhuggingface-cli download ideogram-ai/Ideogram-4.6-dev-Comfy --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\Ideogram-4.6"
    risk: medium

  - action: evaluate_new_arch
    target_repo: apple/FLiTo
    target_host: unknown
    reason: "Apple's single-image → 3D Gaussian-splat model, 819 likes / 68K downloads in <48h. license=apple-amlr needs legal review before fleet download. Uses ml-flito library (MLX runtime) — may need its own installer path on the Spark fleet before any _reg('flito', ...) can be wired."
    command_hint: "# Review license first.\nhuggingface-cli download apple/FLiTo --local-dir D:\\LLM\\ComfyUI\\models\\flito\\FLiTo"
    risk: high

  - action: download_model_weights
    target_repo: MiniMaxAI/MiniMax-H3-Image
    target_host: spark2
    reason: "Image companion to the already-registered minimax_h3 video arch. base_model = MiniMaxAI/MiniMax-H3 → same CLIP (qwen3vl_32b_heretic_minimax_h3_nvfp4.safetensors) + VAE as the video entry — download is additive, not duplicative. 2.0M downloads / 1,679 likes."
    command_hint: "huggingface-cli download MiniMaxAI/MiniMax-H3-Image --local-dir D:\\LLM\\ComfyUI\\models\\minimax_h3_image"
    risk: low

  # ─── Still open from 2026-10-16 (re-filing until acknowledged) ───

  - action: download_and_evaluate_model
    target_repo: Lightricks/LTX-2.5
    target_host: unknown
    reason: "Direct upgrade path for _reg('ltx', ...). HF now shows 11.3M downloads / 16,771 likes — explosive adoption since the previous digest (1.9M / 8K then). Gated=auto; needs HF login the sandbox doesn't have."
    command_hint: "huggingface-cli login  # once\nhuggingface-cli download Lightricks/LTX-2.5 --local-dir D:\\LLM\\ComfyUI\\models\\ltx\\LTX-2.5"
    risk: medium

  - action: audit_sam3_version_on_fleet
    target_repo: facebook/sam3
    target_host: unknown
    reason: "Carryover audit — confirm whether the SAM3Segment ComfyUI node consumed by build_sam3_segment is loading 3.0, 3.1, or still-on-sam2 weights. One-liner on each fleet host; no download yet, just a path check. Blocker for the sam3.1 version-swap below."
    command_hint: "powershell -c \"Get-ChildItem D:\\LLM\\ComfyUI\\models -Recurse -Filter 'sam3*' | Select-Object FullName,Length\""
    risk: low

  - action: download_and_evaluate_model
    target_repo: facebook/sam3.1
    target_host: spark1
    reason: "Weights-only drop-in for the already-wired build_sam3_segment IF the SAM3Segment ComfyUI node loader accepts 3.1-shape weights at the same path. 1.1M downloads / 2,015 likes (>10× since Oct). Audit above runs first."
    command_hint: "huggingface-cli download facebook/sam3.1 --local-dir D:\\LLM\\ComfyUI\\models\\sam3\\sam3.1"
    risk: low

  - action: download_and_evaluate_model
    target_repo: Qwen/Qwen-Image-2.1
    target_host: spark1
    reason: "Base Qwen-Image-2.1 arch. 3,872 likes / 357K downloads. Companion community distill chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized is at 2,135 likes / 1.79M downloads. Operator decision: ship the full-quality lane or the GGUF/distill lane first."
    command_hint: "huggingface-cli download Qwen/Qwen-Image-2.1 --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\Qwen-Image-2.1 --local-dir-use-symlinks False"
    risk: medium

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen
    target_host: spark1
    reason: "Alpha-matte / background-removal adapter on top of LTX-2.5. Depends on LTX-2.5 base weights (download above). ~2 GB, unlocks a build_ltx_remove_bg_video builder."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Alpha-Gen"
    risk: low

  - action: download_and_evaluate_lora_pack
    target_repo: Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler
    target_host: spark1
    reason: "Spatial upscaler adapter on LTX-2.5. Also depends on the LTX-2.5 base. ~2 GB. Pairs with existing supir image upscaler for a full video+image upscale set."
    command_hint: "huggingface-cli download Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler --local-dir D:\\LLM\\ComfyUI\\models\\loras\\LTX-2.5-IC-Upscaler"
    risk: low

  - action: download_and_evaluate_controlnet
    target_repo: alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1
    target_host: spark2
    reason: "Enables build_controlnet_gen on the zit arch (currently an empty cn list). Carryover from 2026-09-22."
    command_hint: "huggingface-cli download alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1 --local-dir D:\\LLM\\ComfyUI\\models\\controlnet\\Z-Image-Turbo-Fun-Union-2.1"
    risk: low

  - action: rerun_upgrade_research_from_lan
    target_repo: null
    target_host: unknown
    reason: "Cloud sandbox egress proxy denies HF + civitai direct CONNECT (403), so tools/upgrade_research.py's live backends fall back to skeleton mode. This run's T1-c adds 8 more archs to the HF arch-query map for when the tool DOES run from the LAN."
    command_hint: "python tools/upgrade_research.py --backends huggingface,civitai,comfy_manager,local_index"
    risk: low

  - action: audit_retirable_weights
    target_repo: null
    target_host: unknown
    reason: "If LTX-2.5 replaces LTXV-2.3, Flux-3-Klein replaces Flux-2-Klein, and TRELLIS.2 replaces Hunyuan3D-2.0, the older weights on D:\\LLM should be flagged for retirement. Mechanical audit: compare architectures.py registered=True set against ComfyUI/models/*. See Follow-up #1 below — tools/audit_disk_vs_registry.py is still unwritten."
    command_hint: "python tools/audit_disk_vs_registry.py  # tool does not yet exist; drafting candidate for a future Tier-1."
    risk: low
```

## Follow-ups filed as future Tier-1 candidates

Items observed but not fixed in this run — scope-larger-than-safe,
or needing the operator's read first, or genuinely out-of-sandbox.

1. **`tools/audit_disk_vs_registry.py` is still a Tier-3 TODO.**
   Named in prior Tier-3 queues since 2026-09-22 but has never been
   written. With this digest's new fleet-download entries
   (TRELLIS.2, Ideogram-4.6, MiniMax-H3-Image, FLiTo), the
   retirable-weights question grows larger each sweep. Writing it
   is a ~100-line Tier-1 candidate for a future digest: read
   `architectures.py` + walk `ComfyUI/models/*`, print paths
   matching `registered=True` arches that have more than one
   weights candidate on disk.

2. **Transport fallback for `tools/upgrade_research.py`.** Still the
   same gap filed in both 2026-09-22 and 2026-10-16 — the tool's HF
   and civitai backends use `urllib`, which the cloud proxy 403s.
   Teaching the `huggingface` backend to prefer an MCP transport
   when one is available would let *this* routine run the ranked
   backend from the cloud. Doable but it broadens the tool's
   dependency surface (would need an MCP client in-process or a
   sidecar), so not shipped here.

3. **`ideogram` + `flito` + `trellis2` arch registrations.** Each is
   a NEW `_reg(...)` landing, not a weights-only swap. All three
   need operator pipeline-shape decisions first:
   - Ideogram: single-file checkpoint shape (close to Flux) vs a
     new custom clip/vae loader?
   - FLiTo: Gaussian-splat output needs a different downstream
     consumer than the mesh pipelines currently exist for.
   - TRELLIS.2: replace Hunyuan3D-2 on the `hunyuan_3d` key, or
     coexist?
   Downgrading any of these to Tier-1 depends on that call.

4. **`flux2klein` weights-retention policy.** Now that `flux3klein`
   has 2.6M real-world downloads (>7× Flux2 Klein's current card),
   the retention question for the operator (keep `flux2klein`
   alongside `flux3klein`, or migrate calibrations?) is no longer
   hypothetical. Not a Tier-1 fix — downstream `lora_calibrations_*`
   entries would move with the decision.

5. **`.hermes.md` verification.** Added in `570f3eb` /
   `eeb2456`; this run didn't audit whether it accurately reflects
   current cloud-session constraints (branch names, sandbox limits,
   MCP server set). Future sweep candidate.

---

_This digest was produced automatically by the `Ecosystem Research
Digest` scheduled task. Sources: HF MCP `hf_fs ls hf://models/trending`,
`search --tag text-to-image|image-to-video|image-to-3d --sort trendingScore`,
`hub_repo_details`; local `tools/upgrade_research.py --dry-run`;
AST scans of `architectures.py`, `workflows.py`, `builders_manifest.json`;
`pytest tests/` (57 passed), `mirror_drift.py` (32/32), 
`builders_manifest_drift.py` (78 methods)._
