# ASCII Viewer

View images, GIFs and videos as colored ASCII art in your terminal. You can also search for a GIF by name on [KLIPY](https://klipy.com).

There is nothing to install by hand: run the script straight from a URL.

## Quick start

```bash
curl -fsSL https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py | python3 - photo.jpg
```

Replace `fructose15/ascii-animation` with the repository that hosts `run.py`. In the examples below, `https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py` stands for that full address.

The `-` after `python3` is required. It tells Python to read the script from the pipe and pass the remaining words to it.

## Usage

```bash
# Local file
curl -fsSL https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py | python3 - photo.png

# Direct link to an image, GIF or video
curl -fsSL https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py | python3 - "https://example.com/animation.gif"

# Video on repeat
curl -fsSL https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py | python3 - video.mp4 --loop

# GIF by name, from KLIPY
curl -fsSL https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py | python3 - happy cat
```

Press `Ctrl+C` to stop.

## Options

| Option | Description |
| --- | --- |
| `-w N`, `--width N` | Output width in characters (never wider than the terminal) |
| `--loop` | Repeat a video forever (GIFs already loop) |
| `--once` | Play a GIF only once |
| `--256` | Use 256 colors instead of 24-bit color |
| `--search` | Search KLIPY even if a file with that name exists |
| `-h`, `--help` | Show help |

## Searching for GIFs

Any input that is not a link, an existing file or something that looks like a file path is searched on KLIPY. The first matching GIF is played.

Search needs a free API key from [partner.klipy.com](https://partner.klipy.com). The script looks for it in this order:

1. The `KLIPY_API_KEY` environment variable:
   ```bash
   export KLIPY_API_KEY="your_key"
   ```
2. The `KLIPY_API_KEY = ""` line near the top of the script.
3. The key saved in `~/.cache/ascii_viewer/klipy_key`.
4. A hidden prompt. A key that works is saved for next time.

Do not commit your API key to a public repository.

## Requirements

- Python 3
- `curl`
- An internet connection for links, KLIPY search and the first-time package setup

The script installs a package only if it is missing:

| Package | Used for |
| --- | --- |
| `Pillow` | Images and GIFs |
| `av` (PyAV) | Videos (installed only when you open one) |

Packages go into `~/.cache/ascii_viewer/`, so your system Python is not modified. If `pip` is not available, the script downloads the official `pip.pyz` from `bootstrap.pypa.io`.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| `SyntaxError` when running the command | Add `-` after `python3` |
| Colors look wrong | Add `--256` |
| The picture lacks detail | Make the terminal font smaller or the window larger |
| `This is a web page, not a media file` | Use a direct link to the file |
| `File not found`, but you meant a GIF name | Add `--search` |
| `KLIPY request failed` | Check your API key; HTTP 429 means you hit the rate limit |

## Limitations

- Videos play without sound.
- YouTube and other web page links are not supported.
- Tested on Linux with Python 3.12. macOS and Windows are untested. On Windows, try `curl.exe` and `python` instead of `curl` and `python3`.

## Uninstall

This removes the downloaded packages and the saved API key:

```bash
rm -rf ~/.cache/ascii_viewer
```

## Credits

GIF search is powered by [KLIPY](https://klipy.com).
