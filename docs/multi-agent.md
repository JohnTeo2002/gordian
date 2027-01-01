# Multi-agent setup (Approach 1: tmux + workstreams-cli)

Run N parallel coding agents (default 3), each in its own tmux window, git
worktree and branch, coordinated by [workstreams-cli](https://pypi.org/project/workstreams-cli/)
and observed from one monitor TUI.

## Prerequisites

| Tool | Status here | Install |
|---|---|---|
| tmux | required | macOS: `brew install tmux` · Debian/Ubuntu: `sudo apt install tmux` · Fedora: `sudo dnf install tmux` |
| workstreams-cli | installed in `.venv` | `.venv/bin/python -m pip install "workstreams-cli[yaml]"` |
| An agent CLI | `claude` found (fallbacks: `codex`, `aider`) | — |
| git repo | required | — |

The scripts prefer `./.venv/bin/workstreams` and fall back to a `workstreams`
on `PATH`.

## Scripts

| Script | What it does |
|---|---|
| `./scripts/agents-up.sh [agent]` | Starts the agent panes (`workstreams start`), creates a tmux session named `agents` hosting the monitor, prints a cheat sheet. Auto-detects `claude` → `codex` → `aider`; override by passing the command as `$1`. |
| `./scripts/agents-monitor.sh [--once]` | Opens the unified `workstreams monitor` TUI (`--once` renders a single frame and exits). |
| `./scripts/agents-dispatch.sh <lane> <prompt> [--wait]` | Sends a prompt to one lane. `<lane>` is the workstream id (`1`–`3`) or name (`ws1`–`ws3`). |

Typical flow:

```bash
./scripts/agents-up.sh                 # bring everything up
tmux attach -t workstreams-gordian     # watch / steer a specific lane
./scripts/agents-dispatch.sh 1 "Fix the failing tests in backend/database"
./scripts/agents-monitor.sh            # dashboard view of all lanes
```

## Isolation model: worktrees and branches

`workstreams init` (already run — config in `.workstreams.yaml`) created three
lanes, each a separate git worktree checked out to its own branch:

| Lane | Worktree path | Branch |
|---|---|---|
| ws1 | `worktrees/ws1` | `ws/1` |
| ws2 | `worktrees/ws2` | `ws/2` |
| ws3 | `worktrees/ws3` | `ws/3` |

All branches start from `base_branch: main`. Agents work **inside their own
worktree**, so edits, test runs and installs never collide across lanes.
`worktrees/` is git-ignored; `.workstreams.yaml` is tracked-ish (untracked —
commit it if you want the setup reproducible for teammates).

workstreams also offers higher-level commands worth knowing:
`workstreams work` (tracked task items), `workstreams pr` (open PRs per lane),
`workstreams merge`, `workstreams logs` / `tail` / `events`. See
`workstreams <cmd> --help`.

## tmux cheat sheet (prefix = `Ctrl+b`)

| Action | Keys / command |
|---|---|
| Attach pane session | `tmux attach -t workstreams-gordian` |
| Attach monitor session | `tmux attach -t agents` |
| Split vertically / horizontally | `Ctrl+b %` / `Ctrl+b "` |
| Next window | `Ctrl+b o` (list: `Ctrl+b w`) |
| Detach | `Ctrl+b d` |
| Kill monitor | `tmux kill-session -t agents` |

## Tear down

```bash
tmux kill-session -t agents                   # monitor session
tmux kill-session -t workstreams-gordian      # agent panes
# Fully remove the lanes (run from the repo root):
git worktree remove worktrees/ws1 && git branch -D ws/1
git worktree remove worktrees/ws2 && git branch -D ws/2
git worktree remove worktrees/ws3 && git branch -D ws/3
# ...or let workstreams clean up after you merge/close the lanes:
workstreams workstream --help
```

Merge lane work back with `git merge ws/1` (or `workstreams pr` /
`workstreams merge`) before removing worktrees, or the branch commits are
only reachable from the branch ref.

## Troubleshooting

- **`workstreams: command not found`** — it lives in the venv: use
  `./.venv/bin/workstreams` or `source .venv/bin/activate`.
- **`no server running on ...`** from tmux — nothing is started yet; run
  `./scripts/agents-up.sh`.
- **Agent not found inside a pane** — the pane inherits the shell PATH; make
  sure `claude`/`codex` is installed for your login shell, or re-run
  `workstreams start --cmd "<full-path-to-agent>"`.
- **Worktree/branch already exists** (e.g. re-running init after a manual
  delete) — reconcile with `git worktree prune`, then
  `git worktree add worktrees/ws1 ws/1`; or `workstreams init --force` to
  rewrite the config (it will not delete existing worktrees).
- **Stale/blank panes after a crash** — `tmux kill-session -t
  workstreams-gordian` and re-run `./scripts/agents-up.sh`.
- **Port conflicts** (e.g. several lanes each running the backend dev
  server) — give each lane its own port via the per-lane `env:` map in
  `.workstreams.yaml` (e.g. `env: { PORT: "8001" }` for ws1) and re-run
  `workstreams start`.
- **Monitor shows a lane as stuck** — `workstreams logs <lane>` or attach to
  the pane and check it interactively.
