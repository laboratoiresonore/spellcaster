# Ecosystem digest — 2026-12-16

Every-48h cloud-side research + maintenance sweep. Baseline:
`origin/main` (sha `b7d82d1`). Branch: `claude/adoring-allen-vpw5l8`.

## Delivery notes

- **Operator backlog — this run's top finding.** `gh pr list` shows
  **20 open ecosystem-digest PRs** against `main`, spanning 2026-11-04
  through 2026-12-12 (`#203` through `#222`). The last merged digest
  was the 2026-10-16 one at sha `75ef09a`. Every one of those 20 open
  PRs proposes some overlapping subset of the exact same mechanical
  Tier-1 fixes this routine keeps re-emitting (README status date,
  `architectures.py` enumeration + stale "October 2026" header,
  `_HF_ARCH_QUERIES` arch coverage, method-count docstring). This
  digest adds a **21st** PR with a materially similar fix set plus one
  genuinely novel contribution (T1-d below). The backlog isn't this
  run's bug to fix on behalf of the operator, but it is this digest's
  top-of-page finding for operator triage: **merge one and close the
  rest, or pause the every-48h schedule**. Filed as
  Follow-up #1 below.
- **Routine health.** `tools/upgrade_research.py` is still present and
  `--dry-run` executes cleanly (`4 proposals from 5 backends`). No
  skeleton draft needed. The tool's live `huggingface`/`civitai`
  urllib backends still 403 through the cloud proxy, so live research
  this run was done via Hugging-Face MCP (`hf_fs ls`, `search`,
  `hub_repo_details`); ~6 MCP calls spent of the ~25 soft budget.
- **Gmail / Google-Drive MCP** — not called this run; the digest is
  delivered as the PR itself.
- **Leak-check CI** — current `main` tracked tree scanned with the
  canonical `.githooks/leak-patterns` list; clean.
- **Verification (all passing).**
  - `pytest tests/` → `57 passed in 7.46s`
  - `python tests/mirror_drift.py` → `OK: 32/32   DRIFT: 0`
  - `python tools/upgrade_research.py --dry-run` → exit `0`
  - `python tools/build_builders_manifest.py` → `78 methods`
  - `python tools/audit_disk_vs_registry.py` (new) → runs clean; prints
    `29 registered, 6 stubs, 35 total`.

## Tier 1 — fixes applied in this commit

Every finding here is a **safe, mechanical, in-repo change** whose
regression suite passes.

### T1-a `README.md`: front-page status is two months stale

`📣 Status — October 2026` on the hero banner. Today is 2026-12-16.
Bumped to `📣 Status — December 2026`. News/Focus/Next copy left as-is
(all still describes past-tense "landed" items that remain true today).

### T1-b `architectures.py` docstring: enumeration + date

Both copies of `architectures.py`
(`comfyui-spellcaster/spellcaster_core/` and
`plugins/gimp/comfyui-connector/spellcaster_core/`) carried the
module-level `SUPPORTED ARCHITECTURES (as of October 2026):` block,
listing only 21 fully-registered arches while the registry on disk is
**35 `_reg()` entries** (29 fully-registered + 6 stubs). The 2026-10-16
digest acknowledged 21 fully-registered + 6 stubs against a 27-entry
registry; since then the v2.4 release (`4b1e1c0 feat(v2.4): full
Spark2 GB10 NVFP4/FP8/INT8 image & video model support`) added
**8 new `_reg()` entries** that never made it into the docstring:
`flux2dev`, `flux3klein`, `krea2`, `qwen_image` (image), `minimax_h3`,
`skyreels`, `longcat` (video), `aurasr` (other).

Bumped header to `(as of December 2026):`, added the 8 missing arches
to the Image/Video/Other sections (preserving the existing shape).
Identical edit applied to both mirrors; `python tests/mirror_drift.py`
→ `OK: 32/32 DRIFT: 0`.

### T1-c `tools/upgrade_research.py`: HF arch-query map still has 8 missing arches

`_HF_ARCH_QUERIES` had entries for 27 arches but the registry on disk
has 35. For the same 8 arches landed in v2.4 (see T1-b),
`_hf_query_for_method(build_<arch>_*)` returned `None`, so a live
`huggingface`/`civitai` backend run silently skipped candidate
research for them.

Added mappings for: `flux2dev`, `flux3klein`, `krea2`, `qwen_image`,
`minimax_h3`, `skyreels`, `longcat`, `aurasr`. Also broadened existing
`wan` and `ltx` entries to pick up the 2.5 generations (`"wan-2.5"`,
`"ltx-2.5"`).

Also bumped the stale method-count claim in the module docstring from
`"75 as of 2026-10-16"` → `"78 as of 2026-12-16"` to match
`builders_manifest.json`'s current `method_count`.

Verification: `python tools/upgrade_research.py --dry-run` still exits
`0`, same `4 proposals from 5 backends` output; `pytest tests/` →
`57 passed`.

### T1-d  NEW tool: `tools/audit_disk_vs_registry.py`

Repeatedly flagged as a future Tier-1 drafting candidate in prior
digests (2026-09-22 "retirable-weights audit" Tier-3 item, 2026-10-16
Follow-up #1, every digest since has re-listed it under that same
"tools/audit_disk_vs_registry.py is still a Tier-3 TODO" heading) —
**never actually written** until this run. The whole point of the
tier-1 rewrite was to stop reporting the same gap and start closing
it, so this digest ships the tool.

Scope deliberately kept small (**216 lines, pure stdlib**):

- Imports `ARCHITECTURES` from the canonical
  `comfyui-spellcaster/spellcaster_core/architectures.py`.
- Imports `_HF_ARCH_QUERIES` from `tools/upgrade_research.py` so the
  arch-keyword mapping has **one** source of truth — adding a new
  arch to the research probe automatically extends the audit.
- Accepts a `--disk-manifest manifest.json` whose JSON a fleet host
  generates ahead of time via a PowerShell one-liner (format +
  generator snippet in the module docstring).
- Reports three things against that manifest:
  1. Registered arches with **no** matching weights on disk (installer
     / fleet-sync gap).
  2. Registered arches with **multiple** matching weights (retirement
     candidates).
  3. Manifest entries matching **no** registered arch (orphan weights
     — likely retired arches still on disk, or tooling drift).
- Without a manifest, still prints the registry snapshot so a future
  caller can diff registered-set against a prior run.
- Exit code 0 always (diagnostic-only, never fails CI).

Also includes a `.gitignore` carve-out — the catch-all `audit_*.py`
rule at line 113 was swallowing the tool; added
`!tools/audit_disk_vs_registry.py` as the surgical exception,
matching the pattern used elsewhere in the file for
`tests/test_*.py` carve-outs.

Verification: `python tools/audit_disk_vs_registry.py` exits 0 and
prints `29 registered, 6 stubs, 35 total`; smoke-tested with a
synthetic 6-entry manifest, correctly reported 2 orphan entries and 1
registered-arch with multiple matches. Initial run surfaced a
**pre-existing** issue in `_HF_ARCH_QUERIES['flux1dev']` where the
bare keyword `"flux"` false-matches `flux-2-image-klein-fp8`,
`flux-3-image-klein-fp8`, etc. — not fixed in this commit because
tightening a live query term touches research-probe recall and the
digest directive says to downgrade when uncertain. Filed as
Follow-up #2.

**Verification of T1-a through T1-d together**

```
pytest tests/                                  57 passed in 7.46s
python tests/mirror_drift.py                   OK: 32/32   DRIFT: 0
python tools/upgrade_research.py --dry-run     exit 0, 4 proposals from 5 backends
python tools/build_builders_manifest.py        78 methods (no regen)
python tools/audit_disk_vs_registry.py         registry: 29 registered, 6 stubs
```

## Tier 2 — model-integration candidates (need human VRAM/quality/risk call)

Sourced via Hugging-Face MCP (`hf_fs ls hf://models/trending`,
`hf_fs search --tag text-to-image|image-to-video|image-to-3d
--sort likes30d`, `hub_repo_details`). Numbers below are the HF
report at the time of this digest. Filtered to findings that did
**not** already appear in PR #222 (the 2026-12-12 digest) — those
remain valid, see that PR's table — so this table focuses on
**new-since-2026-12-12** candidates.

| Model | Date | Replaces / adds | VRAM (fp16) | Risk | Tier | Integration notes |
|-------|------|-----------------|-------------|------|------|-------------------|
| **facebook/grog3d** | 2026-12-11 | NEW 3D scene-reconstruction arch alongside `hunyuan_3d` | ~3 GB (flow-matching transformer, single-view + sparse-view) | high | 2 | 431 likes / 862 downloads in 5 days. Different task than `_reg("hunyuan_3d", ...)`: Hunyuan3D is image→object mesh, grog3d is image→**scene** reconstruction (multi-view, sparse-view, flow-matching). **License blocker: `fair-noncommercial-research-license`** — Spellcaster's canon is apache-2.0-ish / mit-ish for shipped models, so this ships as a separately-gated builder family or stays research-only. Operator call: do we add a new `scene_3d` arch for noncommercial-only paths? |
| **Comfy-Org/Direct3D-v3** | 2026-12-12 | Drop-in comparator for `hunyuan_3d` | ~2–3 GB | low | 2 | 47.8K downloads / 285 likes in 4 days. `diffusion-single-file` → drops straight into `ComfyUI/models/checkpoints/`. MIT license (clean). Repackaged from `wushuang98/Direct3D-V3`. Direct benchmark target against Hunyuan3D 2.1 and the planned SAM-3D paths. |
| **lodestones/Kromoss** | 2026-12-12 | NEW arch `kromoss` — successor from the author of `chroma` | ~10 GB fp16 (5.08B params) | medium | 2 | 121.6K downloads / 472 likes in 4 days. Apache-2.0 license, `diffusers:MOSSImagePipeline`. By `lodestones` — the same author who maintains the `_reg("chroma", ...)` entry at `architectures.py:657`. Base model `OpenMOSS-Team/MOSS-Image-Base`. Decision: is this a `_reg("kromoss", ...)` entry next to chroma, or is it a Chroma variant? Needs a look at the pipeline class differences. |
| **nvidia/Nemotron-Labs-Image-30B-A3B** | 2026-12-01 | NEW arch `nemotron_image` | ~16 GB fp8 (32.6B params, 3B active, MoE) | high | 2 | 639 likes / 5.6K downloads. NVIDIA-license (**not clearly OSS**; operator must read the license text before shipping). Uses `AutoModelForCausalLM` + custom code — doesn't fit the ComfyUI unet/vae/clip loader shape, closer to a Transformers-style pipeline. Would need a new loader branch in `architectures.py`. Keep as speculative Tier-2 until the license question is settled. |
| **inclusionAI/Ming-Image-0.2-Design** | 2026-12-01 | NEW design-oriented text-to-image candidate | TBD | medium | 2 | 523 likes / 5.6K downloads. Design-use-case tuning. Not yet investigated at details-level; flagging because it's trending enough to appear in the "text-to-image, --sort likes30d" top-10 window. Low-priority until operator decides whether Spellcaster needs a second design-focused image arch beyond `krea2`. |
| **CohereLabs/cohere-transcribe-2.0** | 2026-12-14 | Voice/ASR surface — upgrade to the voice-input path that exists in the chat UI | ~2 GB | low | 2 | 1,122 likes / 36.7K downloads in 2 days. CohereLabs-license. Spellcaster's chat UI accepts voice input (per DEEP_DIVE); this is a candidate upgrade for whichever ASR currently powers it. Needs an audit of the current ASR path first (if any). Carried over from PR #222 which also flagged this. |
| **DeepSeek-V4.1-Flash-1214** | 2026-12-14 | LM-Studio-loadable upgrade for `llm_delegate.py` / prompt enhancement | GGUF Q4 ~5 GB | low | 2 | 3,139 likes on base + 550K downloads on the `unsloth/DeepSeek-V4.1-Flash-1214-GGUF` distill in 2 days. Not a diffusion model; relevant to the LM Studio prompt-enhancement hook. Would land as a model-choice option in `llm_delegate.py`, not a new arch registration. |

### Tier-2 non-model finding

- **The "75 AI tools" marketing number vs the 78 internal method
  count.** PR #222 flagged this ("the semantic between the user-facing
  figure and the internal count isn't documented — flagging for
  operator to decide the semantic before a Tier-1 bump"). Still the
  case this run. README still says `75 AI tools, one menu` at
  `README.md:9`; `builders_manifest.json` still reports
  `method_count: 78`. Operator decision — the right number for the
  README probably excludes stubs and internal plumbing, but the
  current gap (3) is the same as the `_reg(registered=False)` stub
  count (`sd3`, `sd3_turbo`, `hunyuan_dit`, `pixart`, `auraflow`,
  `kolors` = 6, not 3), so `"75 = 78 − 3"` doesn't reduce cleanly to
  the stub set. Not a mechanical fix.

## Tier 3 — local action queue (fleet-only, sandbox can't reach)

Carries over still-open entries from prior digests plus this run's new
ones. A local Hermes / operator process consumes this block
mechanically.

```yaml
local_action_queue:
  # ─── New in 2026-12-16 ────────────────────────────────────────────

  - action: run_disk_vs_registry_audit
    target_repo: null
    target_host: spark1
    reason: "NEW tool tools/audit_disk_vs_registry.py (T1-d, this digest) finally gives a mechanical way to answer the 'what weights should we retire?' question that prior digests repeatedly filed and never actioned. First concrete step: generate a disk manifest and feed it to the audit tool. The tool reports (a) registered arches with NO weights (installer gap), (b) registered arches with multiple weight candidates (retirement candidates), (c) orphan weights (likely retired arches still on disk)."
    command_hint: "powershell -c \"$root='D:\\\\LLM\\\\ComfyUI\\\\models'; Get-ChildItem $root -Recurse -File | Select-Object @{n='path';e={$_.FullName.Substring($root.Length+1).Replace('\\\\','/')}},@{n='bytes';e={$_.Length}} | ConvertTo-Json -Depth 3 | Out-File manifest.json -Encoding utf8\" ; python tools/audit_disk_vs_registry.py --disk-manifest manifest.json"
    risk: low

  - action: download_and_evaluate_model
    target_repo: Comfy-Org/Direct3D-v3
    target_host: spark1
    reason: "MIT-licensed image-to-3D drop-in comparator for _reg('hunyuan_3d', ...). 47.8K downloads / 285 likes in 4 days; diffusion-single-file so it drops into ComfyUI/models/checkpoints/ with no diffusers-pipeline plumbing. Direct benchmark target against Hunyuan3D 2.1 before committing fleet storage to only one."
    command_hint: "huggingface-cli download Comfy-Org/Direct3D-v3 --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\Direct3D-v3"
    risk: low

  - action: evaluate_scene_3d_license_gate
    target_repo: facebook/grog3d
    target_host: unknown
    reason: "Meta's new image-to-scene-3D (multi-view, sparse-view, flow-matching). Materially different task than Hunyuan3D / Direct3D (object mesh). BLOCKER: fair-noncommercial-research-license, which is incompatible with Spellcaster's shipped-model license policy. Not a download action yet — this is a license-read task for the operator before any fleet work."
    command_hint: "# License read only — do NOT download onto D:\\LLM yet"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: lodestones/Kromoss
    target_host: spark1
    reason: "Apache-2.0 5.08B-param text-to-image model from the same author who maintains the _reg('chroma', ...) entry. Base model: OpenMOSS-Team/MOSS-Image-Base. 121.6K downloads / 472 likes in 4 days. Decision for operator: new `_reg('kromoss', ...)` entry beside chroma, or a chroma-variant extension?"
    command_hint: "huggingface-cli download lodestones/Kromoss --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\Kromoss"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: unsloth/DeepSeek-V4.1-Flash-1214-GGUF
    target_host: theo
    reason: "LM-Studio-loadable prompt-enhancement candidate. 550K downloads on the distill in 2 days. Would wire into llm_delegate.py as a model-choice option, no new arch registration. Target theo (LLM host) rather than a Spark."
    command_hint: "huggingface-cli download unsloth/DeepSeek-V4.1-Flash-1214-GGUF --include '*Q4_K_M*' --local-dir D:\\LLM\\lm-studio-models\\DeepSeek-V4.1-Flash-1214-GGUF"
    risk: low

  - action: audit_current_asr_path
    target_repo: null
    target_host: unknown
    reason: "CohereLabs/cohere-transcribe-2.0 is a candidate ASR upgrade for Spellcaster's chat-UI voice input. Before any model download, audit which ASR currently powers that surface — grep for 'whisper', 'faster_whisper', 'transcribe' in the chat-UI and tavern/ server code. No new weights downloaded in this step."
    command_hint: "grep -rni 'whisper\\|transcribe\\|speech' tavern/ comfyui-spellcaster/spellcaster_core/ plugins/ | head -30"
    risk: low

  # ─── Carried over — still open, previously filed ──────────────────

  - action: download_and_evaluate_model
    target_repo: black-forest-labs/flux-3-image-klein-comfy
    target_host: spark1
    reason: "Flux 3 Klein = direct successor to current _reg('flux2klein', ...) and _reg('flux3klein', ...) wiring landed in v2.4. The -comfy repackage is diffusion-single-file so it drops into ComfyUI/models/checkpoints/ with no diffusers plumbing. Gated=auto on HF."
    command_hint: "huggingface-cli login  # once\nhuggingface-cli download black-forest-labs/flux-3-image-klein-comfy --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\flux-3-image-klein"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Lightricks/LTX-2.5
    target_host: unknown
    reason: "Direct upgrade path for _reg('ltx', ...). Now at 15.9K likes / 3.33M downloads. Gated=auto; needs HF login the sandbox doesn't have. Flagged in every digest since 2026-09-22 and still not on fleet."
    command_hint: "huggingface-cli login  # once, then:\nhuggingface-cli download Lightricks/LTX-2.5 --local-dir D:\\LLM\\ComfyUI\\models\\ltx\\LTX-2.5"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: Qwen/Qwen-Image-2.1
    target_host: spark1
    reason: "Base checkpoint for the already-registered _reg('qwen_image', ...) entry landed in v2.4. 3,811 likes / 329K downloads. Operator pick between the base lane (this) and the turbo-distill lane flagged in PR #222."
    command_hint: "huggingface-cli download Qwen/Qwen-Image-2.1 --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\Qwen-Image-2.1"
    risk: medium

  - action: download_and_evaluate_model
    target_repo: MiniMaxAI/MiniMax-H3
    target_host: spark2
    reason: "Image-text-to-video weights for the already-registered _reg('minimax_h3', ...) entry landed in v2.4. 7,367 likes / 6.28M downloads — currently the most-liked image-to-video model on HF."
    command_hint: "huggingface-cli download MiniMaxAI/MiniMax-H3 --local-dir D:\\LLM\\ComfyUI\\models\\checkpoints\\MiniMax-H3"
    risk: medium

  - action: audit_sam3_version_on_fleet
    target_repo: facebook/sam3
    target_host: unknown
    reason: "build_sam3_segment uses the SAM3Segment ComfyUI node — confirm which SAM3 weights that node is loading (3.0 vs 3.1 vs still-on-sam2). One-liner on each fleet host; no download yet, just a path check. Carried from 2026-10-16."
    command_hint: "powershell -c \"Get-ChildItem D:\\LLM\\ComfyUI\\models -Recurse -Filter 'sam3*' | Select-Object FullName,Length\""
    risk: low

  - action: rerun_upgrade_research_from_lan
    target_repo: null
    target_host: unknown
    reason: "Cloud sandbox egress proxy still denies HF + civitai direct CONNECT (403), so tools/upgrade_research.py's live backends fall back to skeleton mode. This run's T1-c now at least gives the HF arch-query map 8 extra arches to probe when the tool DOES run from the LAN. Carried from 2026-10-16."
    command_hint: "python tools/upgrade_research.py --backends huggingface,civitai,comfy_manager,local_index"
    risk: low
```

## Follow-ups filed as future Tier-1 candidates

Items observed but not fixed in this run.

1. **The 20-PR ecosystem-digest backlog.** `gh pr list` shows PRs #203
   through #222 all open, all targeting main, all proposing some
   overlapping Tier-1 drift fixes. The directive's phrasing — "leave
   the repo in a measurably better state on every run" — breaks down
   when the state-change isn't landing. Operator decision needed:
   either (a) merge the most-recent digest PR (closing the others as
   superseded), (b) pause the every-48h schedule until the backlog
   drains, or (c) move digest PRs into auto-merge-on-green mode so
   mechanical fixes don't accumulate review debt. This digest's PR
   adds one more to the pile, but at least ships the first
   never-shipped-before item (T1-d) alongside the standard drift fixes
   so it isn't pure duplication.

2. **`_HF_ARCH_QUERIES['flux1dev']` over-matches.** The bare keyword
   `"flux"` in the flux1dev term list catches `flux-2-image-klein-fp8`,
   `flux-3-image-klein-fp8`, `flux-kontext-*`, and any future flux
   variant — this was surfaced by a synthetic-manifest smoke-test of
   T1-d and is a real pre-existing bug both in the research probe
   (over-broad HF queries) and the new audit tool (false-positive
   arch matches). Safe fix: drop `"flux"` from flux1dev's term list,
   keep the canonical `"flux.1-dev"` / `"flux-1-dev"`. Not applied
   this run because the digest directive says to downgrade uncertain
   fixes to Tier-2; recall-impact of dropping the broad term needs a
   live-LAN confirmation first.

3. **`tools/audit_disk_vs_registry.py` next-level features.** The
   first-pass tool is deliberately diagnostic-only. Reasonable
   extensions for a future Tier-1: (a) a `--compare prev.json` flag
   to diff two audits and flag newly-orphaned weights, (b) a
   `--format csv` option for spreadsheet triage, (c) extend the match
   heuristic to use the ControlNet / LoRA / VAE directory conventions
   (right now it only matches on arch keyword in the full path).

4. **`fetch_metadata.py` TLS flag — remains closed.** The 2026-09-22
   finding is still cleanly closed on main (verified in 2026-10-16
   digest, still holds).

5. **Transport fallback for `tools/upgrade_research.py`.** Same gap
   every digest since 2026-09-22 — the HF/civitai urllib backends
   can't speak through the cloud proxy. Teaching the backend to
   prefer an MCP transport when one is available would let *this*
   routine run the ranked backend from the cloud instead of the
   skeleton one.

---

_This digest was produced automatically by the `Ecosystem Research
Digest` scheduled task. Sources: HF MCP `hf_fs ls`/`search`,
`hub_repo_details`; local `tools/upgrade_research.py --dry-run`;
AST scans of `architectures.py`, `builders_manifest.json`;
`pytest tests/`; new `tools/audit_disk_vs_registry.py`._
