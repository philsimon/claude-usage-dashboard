# Claude Usage Dashboard

A single-page dashboard of your Claude Code usage. It charts messages and tokens by model, project, week, weekday, and hour, and it includes a weekday-by-hour heatmap. Filters cover time range, model, project, and measure.

The page runs as a Claude artifact with the `desktop` capability. It needs Claude Desktop on a Mac, so you can install it in the Dock. The data covers Claude Code on that Mac only. It excludes claude.ai chats, Cowork, and other devices.

## Files

- `index.html` holds the page, styles, and script.
- `d3.min.js` is d3 7.8.5, bundled so the page loads no remote code.
- `scripts/build.py` reads `~/.claude/projects/**/*.jsonl` and writes the usage rows.
- `scripts/refresh.sh` runs the build and saves `usage.json` to `~/.claude/cache/claude-usage/`.

## Setup

1. Copy the scripts to the folder the Refresh button expects: `mkdir -p ~/.claude/claude-usage && cp scripts/* ~/.claude/claude-usage/`.
2. Run `zsh ~/.claude/claude-usage/refresh.sh` once to create `usage.json`.
3. Publish `index.html`, `d3.min.js`, and `usage.json` as a Claude artifact with the `{"desktop":{}}` capability, then install it as a Mac app. Grant it full access when prompted.
4. Optional: schedule `refresh.sh` with launchd or cron. The Refresh data button in the app runs the same script.

The artifact panel inside Claude Desktop cannot read the live file. It shows the bundled `usage.json` snapshot instead.

## Privacy

`usage.json` contains your project folder names. The `.gitignore` keeps it out of the repo. Check it before you share a copy.

## Licence

MIT. See `LICENSE`.
