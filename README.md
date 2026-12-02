# Frametrace Market

The list of official [Frametrace](https://github.com/melle62/frametrace) extensions. The
window's **Market** page (in the top bar, next to System tweaks) reads `index.json` from this
repo's `main` and installs what it lists. An extension runs Frametrace for one purpose, such
as benchmarking a game's map again and again; it lives in its own repo and drives Frametrace
through the extension API only. How extensions work, and the rules they follow:
[docs/extensions.md](https://github.com/melle62/frametrace/blob/main/docs/extensions.md).

## How an install is checked

Each entry names an extension's repo, the commit to install and the content hash of its files
at that commit. Install in the window:

1. downloads `https://github.com/<repo>/archive/<ref>.zip`;
2. refuses a zip over 20 MB or 500 files, or with a path that leaves its folder;
3. checks the files' content hash against `sha256` and the manifest's `id` against `id`;
4. then installs it, as `python -m frametrace ext install` does.

So what was reviewed is what installs. The window also marks an installed copy whose files
differ from the listed ones ("Not the reviewed copy") and offers to reinstall it.

## index.json

```json
{"version": 1, "extensions": [
  {"id": "cs2-auto", "name": "Auto CS2 Benchmark", "repo": "melle62/frametrace-cs2-auto",
   "ref": "<full commit SHA>", "version": "0.3.2", "sha256": "<content hash>",
   "games": ["cs2.exe"], "purpose": "...", "access": "..."}
]}
```

| Field | |
|---|---|
| `id` | the manifest's `id` |
| `name`, `version`, `games`, `purpose`, `access` | the manifest's, at `ref`: the Market shows them before anything downloads |
| `repo` | `owner/name` on GitHub. It must be public: the window downloads without signing in |
| `ref` | the full commit SHA that was reviewed, never a branch |
| `sha256` | the content hash of the extension at `ref` (below) |

## Getting listed, or updating

1. The extension follows the rules in docs/extensions.md and its repo is public.
2. Hash a clone checked out at the commit:

   ```powershell
   git -C my-extension checkout <commit>
   python -m frametrace ext hash my-extension
   ```

   The hash covers what `ext install` copies: every file's path and SHA-256, without `.git`,
   `__pycache__` and `*.pyc`, with CRLF read as LF (a Windows clone hashes like GitHub's zip).
3. Open a PR here that adds the entry, or changes `ref`, `version`, `sha256` and anything else
   that changed in the manifest.
4. The check on the PR (`tools/check_index.py`) downloads every listed commit from GitHub and
   checks it exactly as the window does, and that the entry repeats the manifest.
5. Melvin reviews the extension at that commit and merges. The window sees the new list the
   next time its Market page opens.

Only Melvin merges to `main`.
