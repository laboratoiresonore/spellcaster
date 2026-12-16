#!/usr/bin/env python3
"""Audit which architectures in the registry have weights candidates on disk.

Flagged as a Tier-1 drafting candidate in multiple prior ecosystem digests
(2026-09-22, 2026-10-16, 2026-11-xx+) and consistently listed as an open
Tier-3 item under the ``retirable-weights audit`` action — nobody had
written it yet. This is the first skeleton.

The tool itself cannot reach the fleet's `D:\\LLM` from a cloud sandbox —
that's the exact Tier-3 fence the digest routine is built around. Instead
it accepts a local `--disk-manifest <path>` whose JSON an operator or a
Hermes process on the fleet generates ahead of time, then cross-references
each `registered=True` arch against it and prints:

  * arches with NO candidate weights on disk (installer gap)
  * arches with MULTIPLE candidate weights on disk (retirement candidates)
  * manifest entries that match NO registered arch (orphan weights)

Without `--disk-manifest`, it still prints the registry snapshot so a
future caller can at least diff the registered set against a prior run.

The matcher is deliberately conservative: it uses the same arch-keyword
lists as `tools/upgrade_research.py`'s `_HF_ARCH_QUERIES`, so adding a new
arch there automatically extends the audit too. A manifest entry matches
an arch when any of that arch's query terms appears (case-insensitive) in
the entry's path.

MANIFEST FORMAT (what the fleet-side generator emits):

    {
      "generated_at": "2026-12-16T17:00:00Z",
      "host": "spark1",
      "root": "D:\\\\LLM\\\\ComfyUI\\\\models",
      "entries": [
        {"path": "checkpoints/sd_xl_base_1.0.safetensors", "bytes": 6938078334},
        {"path": "unet/flux-2-image-klein-fp8.safetensors", "bytes": 5832194821},
        ...
      ]
    }

A minimal generator for Windows PowerShell:

    powershell -c "$root='D:\\LLM\\ComfyUI\\models'; \
      Get-ChildItem $root -Recurse -File | \
      Select-Object @{n='path';e={$_.FullName.Substring($root.Length+1).Replace('\\','/')}},@{n='bytes';e={$_.Length}} | \
      ConvertTo-Json -Depth 3 | Out-File manifest.json -Encoding utf8"

Exit code 0 always; this is diagnostic-only.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Robust imports — the registry lives beside workflows.py in
# comfyui-spellcaster/spellcaster_core, and the GIMP mirror. Load the
# comfyui-side copy (canonical; mirror_drift.py enforces byte-identity).

_REPO_ROOT = Path(__file__).resolve().parent.parent
_SC_CORE = _REPO_ROOT / "comfyui-spellcaster" / "spellcaster_core"
sys.path.insert(0, str(_SC_CORE))

try:
    import architectures as _arch_mod  # type: ignore
    ARCHITECTURES = _arch_mod.ARCHITECTURES
except Exception as exc:  # pragma: no cover
    print(f"audit_disk_vs_registry: could not import architectures.py: {exc}",
          file=sys.stderr)
    sys.exit(0)  # diagnostic-only — never fail CI

# The arch-keyword map lives in upgrade_research.py. Import it so we never
# drift from the live source of truth.
_TOOLS = _REPO_ROOT / "tools"
sys.path.insert(0, str(_TOOLS))
try:
    from upgrade_research import _HF_ARCH_QUERIES as _ARCH_QUERIES  # type: ignore
except Exception:
    _ARCH_QUERIES = {}


def _registered_arches() -> list[str]:
    """All arches with registered=True (i.e. real build_* dispatch wired)."""
    return sorted(
        k for k, cfg in ARCHITECTURES.items()
        if getattr(cfg, "registered", True)
    )


def _stub_arches() -> list[str]:
    """Placeholder registrations (registered=False)."""
    return sorted(
        k for k, cfg in ARCHITECTURES.items()
        if not getattr(cfg, "registered", True)
    )


def _match_entry_to_arch(path: str) -> list[str]:
    """Return every arch id whose query-terms appear in `path`.

    Case-insensitive substring match. Multiple matches are POSSIBLE and
    expected (e.g. "flux-3-image-klein" matches both ``flux1dev`` via the
    broad "flux" term and ``flux3klein`` via the specific term). The
    caller handles the ambiguity.
    """
    p = path.lower()
    hits: list[str] = []
    for arch, terms in _ARCH_QUERIES.items():
        for term in terms:
            if term.lower() in p:
                hits.append(arch)
                break
    return hits


def audit(manifest_path: str | None) -> dict:
    registered = _registered_arches()
    stubs = _stub_arches()

    result: dict = {
        "registry": {
            "registered": registered,
            "stubs": stubs,
            "total": len(registered) + len(stubs),
        },
        "arch_queries_defined": sorted(_ARCH_QUERIES.keys()),
        "arch_queries_missing_for_registered": sorted(
            a for a in registered if a not in _ARCH_QUERIES
        ),
    }

    if not manifest_path:
        return result

    data = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    entries = data.get("entries", [])
    host = data.get("host", "unknown")
    root = data.get("root", "unknown")

    # Build arch → [paths] and path → [arches]
    arch_to_paths: dict[str, list[dict]] = {a: [] for a in registered + stubs}
    orphan_entries: list[dict] = []

    for e in entries:
        matches = _match_entry_to_arch(e.get("path", ""))
        if not matches:
            orphan_entries.append(e)
            continue
        for a in matches:
            arch_to_paths.setdefault(a, []).append(e)

    missing = [a for a in registered if not arch_to_paths.get(a)]
    multi = {a: paths for a, paths in arch_to_paths.items()
             if a in registered and len(paths) > 1}

    result["manifest"] = {
        "host": host,
        "root": root,
        "entry_count": len(entries),
        "registered_missing_weights": missing,
        "registered_multi_weights": {
            a: [p["path"] for p in paths] for a, paths in multi.items()
        },
        "orphan_entry_count": len(orphan_entries),
        "orphan_examples": [e["path"] for e in orphan_entries[:10]],
    }
    return result


def _format_text(result: dict) -> str:
    out: list[str] = []
    r = result["registry"]
    out.append(f"registry: {len(r['registered'])} registered, "
               f"{len(r['stubs'])} stubs, {r['total']} total")
    missing_queries = result["arch_queries_missing_for_registered"]
    if missing_queries:
        out.append("arch-query map missing entries for registered arches: "
                   + ", ".join(missing_queries))

    m = result.get("manifest")
    if not m:
        out.append("(no --disk-manifest given; registry snapshot only)")
        return "\n".join(out)

    out.append(f"manifest host={m['host']} root={m['root']} "
               f"entries={m['entry_count']} orphans={m['orphan_entry_count']}")
    if m["registered_missing_weights"]:
        out.append("REGISTERED arches with NO weights on disk:")
        for a in m["registered_missing_weights"]:
            out.append(f"  - {a}")
    if m["registered_multi_weights"]:
        out.append("REGISTERED arches with MULTIPLE weights (retirement candidates):")
        for a, paths in m["registered_multi_weights"].items():
            out.append(f"  - {a}  ({len(paths)} files)")
            for p in paths[:5]:
                out.append(f"      {p}")
            if len(paths) > 5:
                out.append(f"      ... and {len(paths) - 5} more")
    if m["orphan_examples"]:
        out.append("ORPHAN weights (no matching arch in registry):")
        for p in m["orphan_examples"]:
            out.append(f"  - {p}")
        if m["orphan_entry_count"] > len(m["orphan_examples"]):
            out.append(f"  ... and {m['orphan_entry_count'] - len(m['orphan_examples'])} more")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Audit arch registry against an on-disk weights manifest.",
    )
    ap.add_argument(
        "--disk-manifest",
        help="Path to a JSON file enumerating weights on a fleet host. "
             "See module docstring for the format.",
        default=None,
    )
    ap.add_argument(
        "--json",
        action="store_true",
        help="Emit JSON instead of human-readable text.",
    )
    args = ap.parse_args(argv)

    result = audit(args.disk_manifest)

    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(_format_text(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
