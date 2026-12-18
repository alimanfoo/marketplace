"""Check the Scena prompts that the pinned plugins' skills play.

With no arguments, fetch each plugin in the marketplace at its pinned commit,
and check every *.scena.xml under its skills folder. Given plugin folders, such
as a local copy of a plugin before its release, check those instead. The
checker is scena-lang at the version of the pinned scena plugin.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

MANIFEST = Path(__file__).parents[1] / ".claude-plugin/marketplace.json"


def git(*arguments):
    """Run git, raising CalledProcessError, with git's message, if it fails."""
    subprocess.run(["git", *arguments], capture_output=True, text=True, check=True)


def fetch(*, name, source, into):
    """Fetch the repository at the pinned commit, and return whether it worked."""
    try:
        git("init", "-q", str(into))
        git("-C", str(into), "fetch", "-q", "--depth=1", source["url"], source["sha"])
        git("-C", str(into), "checkout", "-q", "FETCH_HEAD")
    except subprocess.CalledProcessError as error:
        sha, url = source["sha"][:7], source["url"]
        reason = "; ".join(error.stderr.strip().splitlines())
        print(f"{name}: cannot fetch {sha} from {url}: {reason}")
        return False
    return True


def check(*, name, root, plugin, version):
    """Check every prompt in the plugin's skills folder, and return whether they pass.

    The prompts are named one by one, relative to root, so that the check covers
    the skills folder only and the log shows each prompt it checked.
    """
    skills = plugin / "skills"
    if not skills.is_dir():
        print(f"{name}: no skills folder at {skills}")
        return False
    prompts = sorted(
        str(path.relative_to(root)) for path in skills.rglob("*.scena.xml")
    )
    if not prompts:
        print(f"{name}: no prompts")
        return True
    for prompt in prompts:
        print(f"{name}: checking {prompt}", flush=True)
    checker = ["uvx", f"scena-lang=={version}", "check", *prompts]
    return subprocess.run(checker, check=False, cwd=root).returncode == 0


def main(*, folders):
    marketplace = json.loads(MANIFEST.read_text())
    sources = {plugin["name"]: plugin["source"] for plugin in marketplace["plugins"]}
    # Local plugins need only the pinned scena, which says which checker to run.
    if folders:
        needed = {"scena": sources["scena"]}
    else:
        needed = sources
    with tempfile.TemporaryDirectory() as temporary:
        clones = Path(temporary)
        fetched = [
            name
            for name, source in needed.items()
            if fetch(name=name, source=source, into=clones / name)
        ]
        if "scena" not in fetched:
            return 1
        scena = clones / "scena" / sources["scena"].get("path", "")
        manifest = json.loads((scena / ".claude-plugin/plugin.json").read_text())
        version = manifest["version"]
        print(f"Checking with scena-lang {version}")
        results = [len(fetched) == len(needed)]
        if folders:
            for folder in folders:
                path = Path(folder)
                results.append(
                    check(name=folder, root=path, plugin=path, version=version)
                )
        else:
            for name in fetched:
                root = clones / name
                plugin = root / sources[name].get("path", "")
                results.append(
                    check(name=name, root=root, plugin=plugin, version=version)
                )
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main(folders=sys.argv[1:]))
