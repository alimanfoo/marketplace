# alimanfoo

The plugin marketplace for [dream](https://github.com/alimanfoo/dream),
[scena](https://github.com/alimanfoo/scena) and
[be](https://github.com/alimanfoo/be), for Claude Code and Codex. Each plugin
lives in its own repository, and this marketplace pins each one at a release.

| Plugin | What it is                                                                       |
| ------ | -------------------------------------------------------------------------------- |
| dream  | Tools for developing and maintaining great code with minimal user input.         |
| scena  | A scripting language for agents that makes control flow explicit and checkable. |
| be     | Persona skills for your coding agents.                                           |

## Install

Claude Code:

```sh
claude plugin marketplace add alimanfoo/marketplace
claude plugin install dream@alimanfoo
claude plugin install scena@alimanfoo
claude plugin install be@alimanfoo
```

Codex:

```sh
codex plugin marketplace add alimanfoo/marketplace
codex plugin add dream@alimanfoo
codex plugin add scena@alimanfoo
codex plugin add be@alimanfoo
```

Install only the plugins you want, but install scena with dream, whose skills
run Scena prompts. A plugin's skills appear in the next session you start.

## Update

Codex updates the plugins at the start of a session. Under Claude Code, run:

```sh
claude plugin marketplace update alimanfoo
claude plugin update dream@alimanfoo
```

and likewise for scena and be, then restart.

## Moving from the old marketplaces

Each plugin used to have its own marketplace, named `dream`, `scena` or `be`,
with install IDs such as `dream@dream`. This marketplace replaces them. If you
added one, remove it before you install from this one, so that you never have
two copies of a plugin. Run the lines for the marketplaces you added.

Claude Code, where removing a marketplace uninstalls its plugins:

```sh
claude plugin marketplace remove dream
claude plugin marketplace remove scena
claude plugin marketplace remove be
```

Codex, where removing a marketplace leaves its plugins installed, so remove them
first:

```sh
codex plugin remove dream@dream
codex plugin marketplace remove dream
codex plugin remove scena@scena
codex plugin marketplace remove scena
codex plugin remove be@be
codex plugin marketplace remove be
```

## Pinning a release

Each entry in `.claude-plugin/marketplace.json` pins its plugin by commit `sha`
alone, with no `ref`: a tag can move, and a commit cannot. Every plugin's
release ends with a pull request here that sets the plugin's `sha` to the
commit of its new tag, which in the plugin's repository is:

```sh
git rev-parse 'v<version>^{commit}'
```

Open one pull request per release. A joint release, such as a change to Scena
together with the dream prompts that need it, moves both pins in one pull
request.

CI checks every pull request and every push to main:

1. `claude plugin validate .` accepts the manifest.
2. Every `sha` is the commit of a `v*` tag in its plugin's repository
   (`scripts/check_pins.py`).
3. `scena-lang check`, at the pinned scena's version, accepts every Scena prompt
   under each pinned plugin's `skills/` folder (`scripts/check_prompts.py`).

To run check 3 on a plugin before you release it, pass its folder:

```sh
python3 scripts/check_prompts.py path/to/dream/plugins/dream
```
