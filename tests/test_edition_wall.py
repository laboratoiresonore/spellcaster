#!/usr/bin/env python3
"""The SFW/NSFW edition wall -- proves a public build only ever targets the
public SFW repo, and that a filled alternate-edition value is detected.

The edition selector lives in ``installer/install_remote.py``
(``resolve_edition_repo``) and the Guild's repo in ``tavern/guild_launcher.py``.
Both read a NEUTRAL runtime setting; the public tree names no private edition.

Each case runs the REAL module in a subprocess so the installer's heavy import
(install.py reconfigures stdout at import) stays out of the pytest process, and
so the module-level env read happens fresh per case. No network, read-only.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INSTALLER = REPO / "installer"
TAVERN = REPO / "tavern"

# Windows: never flash a console window when spawning (NO-POLL-STORM).
_CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0

SFW_REPO = "laboratoiresonore/spellcaster"
NEUTRAL_ENV = "SPELLCASTER_ALT_REPO"
NEUTRAL_GUILD_ENV = "SPELLCASTER_ALT_GUILD_REPO"
# An invented, obviously-not-ours repo for the "filled value" case.
INVENTED = "example-org/invented-edition"

# The old names are assembled from parts so THIS test file never embeds the
# private literal (same discipline the hygiene scanner enforces).
_OLD_ENV = "SPELLCASTER_" + "NSFW_REPO"
_OLD_GUILD_ENV = "SPELLCASTER_" + "NSFW_GUILD_REPO"


def _run(snippet: str, add_path: Path, env_overrides: dict) -> dict:
    env = dict(os.environ)
    for k in (NEUTRAL_ENV, NEUTRAL_GUILD_ENV, _OLD_ENV, _OLD_GUILD_ENV):
        env.pop(k, None)
    env.update(env_overrides)
    code = f"import sys, json\nsys.path.insert(0, r'{add_path}')\n" + snippet
    r = subprocess.run([sys.executable, "-c", code], capture_output=True,
                       text=True, cwd=str(REPO), env=env,
                       creationflags=_CREATE_NO_WINDOW, timeout=120)
    assert r.returncode == 0, f"subprocess failed: {r.returncode}\n{r.stderr}"
    # The module may print a line of its own; our JSON is the last stdout line.
    last = [ln for ln in r.stdout.splitlines() if ln.strip()][-1]
    return json.loads(last)


_INSTALL_SNIPPET = (
    "import install_remote as m\n"
    "print(json.dumps({'resolve': list(m.resolve_edition_repo()), "
    "'nsfw_repo': m.NSFW_REPO, 'is_sfw': m.IS_SFW_BUILD, 'sfw_repo': m.SFW_REPO}))"
)
_GUILD_SNIPPET = (
    "import guild_launcher as g\n"
    "print(json.dumps({'guild_repo': g._GUILD_REPO}))"
)


def test_default_build_is_sfw():
    """Neutral env unset -> the public SFW repo, is_sfw True. The default wall."""
    out = _run(_INSTALL_SNIPPET, INSTALLER, {})
    assert out["sfw_repo"] == SFW_REPO
    assert out["resolve"] == [SFW_REPO, True]
    assert out["is_sfw"] is True
    assert out["nsfw_repo"] == ""          # empty on a SFW build


def test_filled_value_is_detected_as_non_sfw():
    """A filled alternate-edition value (invented repo) flips is_sfw False --
    a build pointed anywhere but the public repo is detected, not silently SFW."""
    out = _run(_INSTALL_SNIPPET, INSTALLER, {NEUTRAL_ENV: INVENTED})
    assert out["resolve"] == [INVENTED, False]
    assert out["is_sfw"] is False
    assert out["nsfw_repo"] == INVENTED
    # The public SFW repo constant never moves, whatever the alt value is.
    assert out["sfw_repo"] == SFW_REPO


def test_resolver_arg_overrides_env():
    """resolve_edition_repo(arg) is pure: empty arg -> SFW even if env is set."""
    out = _run(
        "import install_remote as m\n"
        "print(json.dumps({'empty': list(m.resolve_edition_repo('')), "
        "'filled': list(m.resolve_edition_repo('x/y'))}))",
        INSTALLER, {NEUTRAL_ENV: INVENTED})
    assert out["empty"] == [SFW_REPO, True]
    assert out["filled"] == ["x/y", False]


def test_guild_default_repo_is_sfw():
    """No token file and neutral env unset -> the Guild targets the SFW repo."""
    out = _run(_GUILD_SNIPPET, TAVERN, {})
    assert out["guild_repo"] == SFW_REPO


def test_public_source_has_no_old_env_name():
    """Regression: the old (private-named) env vars must not reappear in the
    public installer or guild launcher source."""
    for rel in ("installer/install_remote.py", "tavern/guild_launcher.py"):
        text = (REPO / rel).read_text(encoding="utf-8")
        assert _OLD_ENV not in text, f"{rel} still names {_OLD_ENV}"
        assert _OLD_GUILD_ENV not in text, f"{rel} still names {_OLD_GUILD_ENV}"
