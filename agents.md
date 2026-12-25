# AGENTS.md

Instructions for AI coding agents working on this repository.

## Project

ASCII Viewer shows images, GIFs and videos as colored ASCII art in a terminal, and searches KLIPY for GIFs by name. Users run it straight from a URL:

```bash
curl -fsSL https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py | python3 - <file | link | gif name>
```

| File | Purpose |
| --- | --- |
| `ascii_viewer.py` | The whole program |
| `README.md` | Overview and quick start |
| `MANUAL.md` | Full reference |
| `ascii_viewer.1` | Man page generated from `MANUAL.md` |

## Hard rules

- Keep the program in one file. It runs from stdin, so it cannot rely on `__file__` or sibling files.
- stdin holds the script itself. Do not use `input()` or `sys.stdin`; `getpass` reads from the terminal.
- All code, comments and messages are in English.
- Load third-party packages through `require()`: check first, install only if missing, and install into `~/.cache/ascii_viewer/`. Never modify the system Python.
- Import `av` only when a video is opened.
- Always restore the terminal (cursor, colors, main screen), including after `Ctrl+C`.
- Never commit or print an API key. The KLIPY request URL contains the key, so do not print that URL.
- Keep the "Powered by KLIPY" caption and skip results whose type is `ad`.
- Do not use syntax newer than Python 3.8.

## Checks

There is no test suite. Run these after every change (`ffmpeg` is needed to make test files).

```bash
python3 -c "import ast; ast.parse(open('ascii_viewer.py').read(), feature_version=(3, 8))"

ffmpeg -loglevel error -y -f lavfi -i testsrc=size=320x240 -frames:v 1 /tmp/test.png
ffmpeg -loglevel error -y -f lavfi -i testsrc=size=160x120:rate=10 -t 1 /tmp/test.gif
ffmpeg -loglevel error -y -f lavfi -i testsrc=size=320x240:rate=25 -t 2 -pix_fmt yuv420p /tmp/test.mp4

# Clean environment, so the package installation is tested too
python3 -m venv /tmp/venv
export TEST_HOME=$(mktemp -d)
for f in png gif mp4; do
  cat ascii_viewer.py | HOME=$TEST_HOME /tmp/venv/bin/python - /tmp/test.$f --once
done
```

## Testing KLIPY search

Do not call the real API from tests. Point a temporary copy of the script at a local mock server by changing `KLIPY_API`, and relax the `https://` check on the GIF link in that copy.

The script expects this response:

```json
{"result": true, "data": {"data": [
  {"title": "Cat", "file": {"md": {"gif": {"url": "https://..."}}}}
]}}
```

Cover a valid key, a rejected key (HTTP 401), no results and a non-ASCII query.

## Documentation

When options or behavior change, update the script docstring, `README.md` and `MANUAL.md`, then rebuild the man page (GNU `sed`):

```bash
pandoc -s -f gfm -t man --shift-heading-level-by=-1 -V title=ASCII_VIEWER -V section=1 \
  -V header="User Commands" -V date="$(date +%F)" MANUAL.md -o ascii_viewer.1
sed -i -e '/Define V font/,/^\.TH /{/^\.TH /!d}' -e 's/\\f\[[VC]\]/\\f[R]/g' ascii_viewer.1
```

## Known gaps

- KLIPY search has only been tested against a mock server.
- macOS, Windows and the no-`pip` fallback are untested.
- If a key from the environment or the script is rejected, the saved key file is deleted as well.
