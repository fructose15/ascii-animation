# ASCII Viewer Manual

## NAME

ascii_viewer - view images, GIFs and videos as colored ASCII art

## SYNOPSIS

```
curl -fsSL https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py | python3 - [options] <file | link | gif name>
python3 run.py [options] <file | link | gif name>
```

`https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py` is the direct (raw) address of `ascii_viewer.py`.

## DESCRIPTION

The program draws each pixel of a picture as one colored character. From dark to bright it uses the characters ` .:-=+*#%@`. The picture is fitted to the terminal and keeps its proportions.

A still image is printed once and stays in the scrollback. A GIF or video plays on a separate screen, and your previous screen returns when it ends. If the terminal cannot keep up, frames are skipped.

## INPUT

The input is handled by the first rule that matches.

1. A link starting with `http://` or `https://` is downloaded. It must point to the media file itself, not to a web page.
2. An existing local file is opened.
3. Text that looks like a path gives "File not found". This means it starts with `.`, `~` or `/`, contains a path separator, or ends with a media extension such as `.gif` or `.mp4`.
4. Anything else is searched on KLIPY as a GIF name.

With `--search`, the input is always searched on KLIPY.

## OPTIONS

### -h, --help

Show help and exit.

### -w N, --width N

Set the output width to N characters. It is never wider than the terminal.

### --loop

Repeat a video forever. GIFs loop by default.

### --once

Play a GIF only once.

### --256

Use 256 colors instead of 24-bit color. This is selected automatically in macOS Terminal unless it reports 24-bit support.

### --search

Search KLIPY even if a file with that name exists.

## KEYS

Press `Ctrl+C` to stop.

## GIF SEARCH

Searching by name needs a free API key from <https://partner.klipy.com>. The first matching GIF is played, with its title and "Powered by KLIPY" below it.

The key is taken from the `KLIPY_API_KEY` environment variable, then the `KLIPY_API_KEY` line in the script, then the saved key file. If none is set, you are asked for it. The typed text is hidden, and a key that works is saved. If KLIPY rejects a key (HTTP 401, 403 or 404), the saved key file is removed.

## EXAMPLES

Show a local image, 80 characters wide:

```
curl -fsSL https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py | python3 - -w 80 photo.png
```

Play a video on repeat:

```
curl -fsSL https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py | python3 - video.mp4 --loop
```

Play a GIF from a link, once:

```
curl -fsSL https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py | python3 - "https://example.com/a.gif" --once
```

Search for a GIF by name:

```
curl -fsSL https://raw.githubusercontent.com/fructose15/ascii-animation/refs/heads/main/run.py | python3 - happy cat
```

## ENVIRONMENT

- `KLIPY_API_KEY`: the API key for GIF search.
- `COLUMNS`, `LINES`: override the detected terminal size.
- `TERM_PROGRAM`, `COLORTERM`: used to choose the color mode.

## FILES

- `~/.cache/ascii_viewer/py3.X/`: packages installed by the program.
- `~/.cache/ascii_viewer/klipy_key`: the saved API key.

## DEPENDENCIES

Python 3 and `curl` are required. `Pillow` is installed if missing, and `av` is installed when a video is first opened. If `pip` is not available, the official `pip.pyz` is downloaded. The system Python is not modified.

## EXIT STATUS

- `0`: success.
- `1`: an error occurred and a message was printed.
- `2`: invalid command-line arguments.
- `130`: stopped with `Ctrl+C`.

## DIAGNOSTICS

- **Download failed**: check the link and your connection.
- **File not found**: check the path, or add `--search` if you meant a GIF name.
- **This is a web page, not a media file**: use a direct link to the file.
- **Cannot display this file**: the file is damaged or its format is not supported.
- **Could not install**: check your connection. Your system may have no ready-made package.
- **No API key**: set `KLIPY_API_KEY`.
- **Cannot reach KLIPY**: check your connection.
- **KLIPY request failed**: check the key. HTTP 429 means the rate limit was reached.
- **No GIF found on KLIPY**: try another name.
- **SyntaxError** (from Python): make sure `-` follows `python3`.

## LIMITATIONS

Videos have no sound. YouTube and other web page links are not supported. The program has been tested on Linux only.

## SECURITY

Piping a script from a URL into Python runs whatever that address serves. Only use addresses you trust.
