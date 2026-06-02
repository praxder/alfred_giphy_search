# GIPHY Search — Alfred Workflow

Search [GIPHY](https://giphy.com) from Alfred and browse results in a **3×3 Grid View** of static first frames.

- **Enter** — copy the GIF to the clipboard as a file, so it **animates when pasted** into Slack, Messages, etc.
- **Shift+Enter** — open the GIF in your browser (plays the animation).
- **Space / ⌘Y** — Quick Look the selected GIF (plays the animation).

_Powered by GIPHY._

## Requirements

- macOS with **Alfred 5.5+** and the **Powerpack** (Grid View requires 5.5+).
- `/usr/bin/python3` (ships with the Xcode Command Line Tools: `xcode-select --install`). No third-party Python packages are used.

## Setup

1. **Get a GIPHY API key** — sign in at [developers.giphy.com](https://developers.giphy.com), *Create an App* → *API*, and copy the key.
2. **Install the workflow** — run `./install.sh` (see Development), or double-click a packaged `.alfredworkflow`.
3. **Configure** — in Alfred → Workflows → *GIPHY Search* → *Configure Workflow* (the `[𝓍]` button):
   - **GIPHY API Key** — paste your key (not exported when you share the workflow).
   - **Rating** — maximum content rating (`g`, `pg`, `pg-13`, `r`). Default `pg-13`.

## Usage

```
gif happy cat        Search GIPHY; results appear in a 3×3 grid
  Enter              Copy the GIF (animates when pasted)
  Shift+Enter        Open the GIF in your browser
  Space / ⌘Y         Quick Look the GIF (animated)

⌘⌥G                  Global hotkey: open Alfred prefilled with "gif "
```

Search runs when you press Enter after typing your query (not on every keystroke) to stay within GIPHY's rate limit.

### Changing the hotkey

The default global hotkey is **⌘⌥G**. Alfred has no shortcut field in the *Configure Workflow* panel, so to change it: Alfred → Workflows → *GIPHY Search* → double-click the **Hotkey** object (top-left of the canvas) → re-record. Editing in Alfred is fine here; just don't re-run `install.sh` afterward without copying your recorded hotkey back, since `info.plist` is canonical.

## How it works

`Keyword → Run Script (workflow.search) → Grid View → actions`. The search script calls the GIPHY search API, downloads each result's static first frame (`fixed_width_still`) into Alfred's workflow cache, and emits Grid View JSON whose `icon` is the local still and `arg`/`quicklookurl` is the animated GIF (`downsized`). On Enter, `workflow.action copy-gif` downloads the GIF to a persistent cache path and copies it as a `POSIX file` reference (a file copy preserves animation; raw image data would paste only the first frame).

## Development

```sh
# Run the test suite (stdlib unittest, no network)
/usr/bin/python3 -m unittest discover -s tests -t .

# Install / update the workflow in Alfred
./install.sh
```

The source in this directory is canonical. `install.sh` copies it into Alfred's workflows folder. **Do not edit `info.plist` from inside Alfred's editor while iterating** — Alfred rewrites the file; edit here and re-run `install.sh`.

## Attribution

GIPHY's API Terms of Service require visible **"Powered By GIPHY"** attribution. It is shown in each result's subtitle and in the prompt before you type a query. For full compliance, replace `icon.png` with the official "Powered by GIPHY" mark from GIPHY's brand resources.
