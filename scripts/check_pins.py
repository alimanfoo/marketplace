"""Check that every plugin in the marketplace is pinned at a release.

A release is the commit of a v* tag in the plugin's repository.
"""

import json
import subprocess
import sys
from pathlib import Path

MANIFEST = Path(__file__).parents[1] / ".claude-plugin/marketplace.json"


def release_commits(url):
    """Return the commit of each v* tag in the repository at url, or None.

    It returns None if git cannot list the tags, and git's message goes to
    stderr.
    """
    listing = subprocess.run(
        ["git", "ls-remote", "--tags", url, "refs/tags/v*"],
        stdout=subprocess.PIPE,
        text=True,
        check=False,
    )
    if listing.returncode:
        return None
    commits = {}
    for line in listing.stdout.splitlines():
        sha, ref = line.split("\t")
        tag = ref.removeprefix("refs/tags/").removesuffix("^{}")
        # An annotated tag is listed twice, and its ^{} line names its commit.
        if ref.endswith("^{}"):
            commits[tag] = sha
        else:
            commits.setdefault(tag, sha)
    return commits


def main():
    passed = True
    for plugin in json.loads(MANIFEST.read_text())["plugins"]:
        name, source = plugin["name"], plugin["source"]
        commits = release_commits(source["url"])
        if commits is None:
            print(f"{name}: cannot list the tags of {source['url']}", flush=True)
            passed = False
            continue
        tags = [tag for tag, sha in commits.items() if sha == source["sha"]]
        if tags:
            print(f"{name}: {source['sha']} is {', '.join(tags)}", flush=True)
        else:
            print(f"{name}: {source['sha']} is not the commit of a v* tag", flush=True)
            passed = False
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
