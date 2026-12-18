"""Check the Scena prompts that the pinned plugins' skills play.

With no arguments, fetch each plugin in the marketplace at its pinned commit,
and check every *.scena.xml under its skills folder. Given plugin directories,
such as a local copy of a plugin before its release, check those instead. The
checker is scena-lang at the version of the pinned scena plugin.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

MANIFEST = Path(".claude-plugin/marketplace.json")


def fetch(*, source, into):
    """Fetch the repository at the pinned commit, and return the plugin's folder."""
    subprocess.run(["git", "init", "-q", into], check=True)
    for arguments in (
        ["fetch", "-q", "--depth=1", source["url"], source["sha"]],
        ["checkout", "-q", "FETCH_HEAD"],
    ):
        subprocess.run(["git", "-C", into, *arguments], check=True)
    return into / source.get("path", "")


def check(*, label, root, plugin, version):
    """Check the prompts under the plugin's skills folder, and return whether they pass.

    The prompts are named relative to root, and are passed explicitly, because
    the checker searches only Git's tracked files when it is given none.
    """
    prompts = sorted(
        str(path.relative_to(root)) for path in plugin.glob("skills/**/*.scena.xml")
    )
    if not prompts:
        print(f"{label}: no prompts")
        return True
    for prompt in prompts:
        print(f"{label}: checking {prompt}", flush=True)
    checker = ["uvx", f"scena-lang=={version}", "check", *prompts]
    return subprocess.run(checker, check=False, cwd=root).returncode == 0


def main(*, directories):
    sources = {
        plugin["name"]: plugin["source"]
        for plugin in json.loads(MANIFEST.read_text())["plugins"]
    }
    with tempfile.TemporaryDirectory() as temporary:
        plugins = {
            name: fetch(source=sources[name], into=Path(temporary, name))
            for name in (["scena"] if directories else sources)
        }
        manifest = plugins["scena"] / ".claude-plugin/plugin.json"
        version = json.loads(manifest.read_text())["version"]
        print(f"Checking with scena-lang {version}")
        if directories:
            targets = [(name, Path(name), Path(name)) for name in directories]
        else:
            targets = [
                (f"{name} at {sources[name]['sha'][:7]}", Path(temporary, name), plugin)
                for name, plugin in plugins.items()
            ]
        passed = [
            check(label=label, root=root, plugin=plugin, version=version)
            for label, root, plugin in targets
        ]
    return 0 if all(passed) else 1


if __name__ == "__main__":
    sys.exit(main(directories=sys.argv[1:]))
