import argparse
import getpass
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse

KLIPY_API_KEY = ""  # optional: paste your key here so users are not asked for one
KLIPY_API = "https://api.klipy.com/api/v1"
KEY_FILE = os.path.join(os.path.expanduser("~"), ".cache", "ascii_viewer", "klipy_key")
MEDIA_TYPES = (".gif", ".png", ".jpg", ".jpeg", ".webp", ".bmp",
               ".mp4", ".mkv", ".webm", ".mov", ".avi")

CHARS = " .:-=+*#%@"  # from darkest to brightest
# Brighten colors a bit, because thin characters look dim on a dark background
BOOST = bytes(int(255 * (v / 255) ** 0.75) for v in range(256))
# Missing packages are installed here, so the system Python is never modified
DEPS_DIR = os.path.join(os.path.expanduser("~"), ".cache", "ascii_viewer",
                        "py{}.{}".format(*sys.version_info[:2]))
sys.path.append(DEPS_DIR)


def download(url, path):
    command = ["curl", "-fL", "--progress-bar", "-A", "Mozilla/5.0 (ascii-viewer)",
               "-o", path, url]
    if subprocess.call(command) != 0:
        sys.exit("[error] Download failed: " + url)


def require(module, package):
    """Check that a module exists; install its package first if it does not."""
    try:
        return importlib.import_module(module)
    except ImportError:
        print(f"[setup] '{package}' not found. Installing...", file=sys.stderr)

    os.makedirs(DEPS_DIR, exist_ok=True)
    pip = [sys.executable, "-m", "pip"]
    if subprocess.call(pip + ["--version"], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL) != 0:
        # This system has no pip: fetch the official standalone pip
        pyz = os.path.join(DEPS_DIR, "pip.pyz")
        download("https://bootstrap.pypa.io/pip/pip.pyz", pyz)
        pip = [sys.executable, pyz]

    command = pip + ["install", "--quiet", "--upgrade", "--only-binary=:all:",
                     "--target", DEPS_DIR, package]
    if subprocess.call(command, stdin=subprocess.DEVNULL) != 0:
        sys.exit(f"[error] Could not install '{package}'.")
    importlib.invalidate_caches()
    print(f"[setup] '{package}' installed.", file=sys.stderr)
    return importlib.import_module(module)


def search_klipy(query):
    """Return (gif_url, caption) for the best KLIPY match of a name."""
    key = os.environ.get("KLIPY_API_KEY") or KLIPY_API_KEY
    if not key and os.path.isfile(KEY_FILE):
        with open(KEY_FILE) as handle:
            key = handle.read().strip()
    typed = not key
    if typed:
        print("Searching by name needs a free KLIPY API key: https://partner.klipy.com",
              file=sys.stderr)
        try:
            key = getpass.getpass("Paste your API key (input is hidden): ").strip()
        except EOFError:
            key = ""
        if not key:
            sys.exit("[error] No API key. Set the KLIPY_API_KEY environment variable.")

    url = f"{KLIPY_API}/{urllib.parse.quote(key, safe='')}/gifs/search"
    command = ["curl", "-sSG", "--max-time", "20", "-w", "\n%{http_code}",
               "--data-urlencode", "q=" + query,
               "-d", "per_page=8", "-d", "format_filter=gif", url]
    result = subprocess.run(command, stdout=subprocess.PIPE)
    body, _, status = result.stdout.decode("utf-8", "replace").rpartition("\n")
    if result.returncode != 0:
        sys.exit("[error] Cannot reach KLIPY. Check your internet connection.")
    try:
        reply = json.loads(body)
    except ValueError:
        reply = {}
    if status != "200" or not reply.get("result"):
        if status in ("401", "403", "404") and os.path.isfile(KEY_FILE):
            os.remove(KEY_FILE)  # forget a key that no longer works
        reason = "rate limit reached" if status == "429" else "check your API key"
        sys.exit(f"[error] KLIPY request failed (HTTP {status}): {reason}.")

    if typed:  # the key works: save it, readable by this user only
        os.makedirs(os.path.dirname(KEY_FILE), exist_ok=True)
        flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
        with open(os.open(KEY_FILE, flags, 0o600), "w") as handle:
            handle.write(key)

    for item in (reply.get("data") or {}).get("data") or []:
        if item.get("type") == "ad":
            continue
        files = item.get("file") or item.get("files") or {}
        for size in ("md", "sm", "hd", "xs"):
            link = str(((files.get(size) or {}).get("gif") or {}).get("url", ""))
            if link.startswith("https://"):
                title = str(item.get("title") or query)
                title = "".join(c for c in title if c.isprintable())
                return link, title + " - Powered by KLIPY"
    sys.exit("[error] No GIF found on KLIPY for: " + query)


def fit(width, height, wanted, animated, reserve=1):
    """Return (columns, rows). A terminal cell is about twice as tall as wide."""
    term = shutil.get_terminal_size((80, 24))
    max_rows = max(1, term.lines - reserve)
    cols = min(wanted or term.columns, term.columns)
    rows = cols * height / width / 2
    if rows > max_rows and (animated or not wanted):
        rows = max_rows
        cols = rows * 2 * width / height
    return max(1, int(cols)), max(1, int(rows))


def cube(value):
    """Map 0-255 to the 0-5 levels of the 256-color palette."""
    return 0 if value < 48 else 1 if value < 115 else (value - 35) // 40


def render(image, use_256):
    """Turn an RGB image (1 pixel = 1 character) into colored text lines."""
    cols, rows = image.size
    raw = image.tobytes()
    bright = raw.translate(BOOST)
    lines = []
    for y in range(rows):
        parts, last = [], None
        for i in range(y * cols * 3, (y + 1) * cols * 3, 3):
            luma = raw[i] * 299 + raw[i + 1] * 587 + raw[i + 2] * 114
            char = CHARS[luma * len(CHARS) // 256000]
            if char != " ":
                r, g, b = bright[i], bright[i + 1], bright[i + 2]
                if use_256:
                    color = f"\033[38;5;{16 + 36 * cube(r) + 6 * cube(g) + cube(b)}m"
                else:
                    color = f"\033[38;2;{r};{g};{b}m"
                if color != last:
                    parts.append(color)
                    last = color
            parts.append(char)
        lines.append("".join(parts) + "\033[0m")
    return lines


def picture_frames(path):
    """Yield (time, duration, width, height, resize) for an image or GIF."""
    from PIL import Image, ImageOps, ImageSequence

    with Image.open(path) as source:
        still = not getattr(source, "is_animated", False)
        clock = 0.0
        for frame in ImageSequence.Iterator(source):
            picture = ImageOps.exif_transpose(frame) if still else frame
            rgba = picture.convert("RGBA")  # also loads the frame duration
            duration = frame.info.get("duration") or 100
            duration = (100 if duration < 20 else duration) / 1000
            canvas = Image.new("RGB", rgba.size, "black")
            canvas.paste(rgba, mask=rgba.getchannel("A"))
            yield (clock, duration, canvas.width, canvas.height,
                   lambda cols, rows, img=canvas: img.resize((cols, rows)))
            clock += duration


def video_frames(path):
    """Yield (time, duration, width, height, resize) for a video."""
    import av

    with av.open(path) as container:
        stream = container.streams.video[0]
        stream.codec_context.thread_type = "AUTO"  # faster decoding
        duration = 1 / float(stream.average_rate or 25)
        first = None
        for index, frame in enumerate(container.decode(stream)):
            now = frame.time if frame.time is not None else index * duration
            first = now if first is None else first
            turn = int(getattr(frame, "rotation", 0) or 0)  # phone videos
            sideways = turn % 180 != 0
            width, height = frame.width, frame.height
            if sideways:
                width, height = height, width

            def resize(cols, rows, frame=frame, turn=turn, sideways=sideways):
                w, h = (rows, cols) if sideways else (cols, rows)
                image = frame.reformat(w, h, "rgb24").to_image()
                return image.rotate(turn, expand=True) if turn else image

            yield now - first, duration, width, height, resize


def show_still(frames, args):
    for _, _, width, height, resize in frames:
        cols, rows = fit(width, height, args.width, animated=False)
        print("\n".join(render(resize(cols, rows), args.use_256)))
    if args.caption:
        print(args.caption)


def play(make_frames, loop, args):
    out = sys.stdout
    out.write("\033[?1049h\033[?25l\033[2J")  # alternate screen, hide cursor
    try:
        while True:
            start = time.monotonic()
            drawn = end = 0.0
            for at, duration, width, height, resize in make_frames():
                end = at + duration
                late = time.monotonic() - start - at
                if late > 0.05 and time.monotonic() - drawn < 0.25:
                    continue  # skip this frame to stay in sync
                cols, rows = fit(width, height, args.width, animated=True,
                                 reserve=2 if args.caption else 1)
                lines = render(resize(cols, rows), args.use_256)
                if args.caption:
                    lines.append(args.caption[:shutil.get_terminal_size().columns])
                time.sleep(max(0, start + at - time.monotonic()))
                out.write("\033[?2026h\033[H" + "\033[K\n".join(lines)
                          + "\033[K\033[J\033[?2026l")
                out.flush()
                drawn = time.monotonic()
            time.sleep(max(0, start + end - time.monotonic()))
            if not loop:
                break
    finally:
        out.write("\033[0m\033[?25h\033[?1049l")  # restore the terminal
        out.flush()


def main():
    parser = argparse.ArgumentParser(
        prog="python3 -",
        description="Colored ASCII viewer for images, GIFs and videos.")
    parser.add_argument("source", nargs="+",
                        help="local file, direct http(s) link, or a GIF name")
    parser.add_argument("--search", action="store_true", help="always search KLIPY")
    parser.add_argument("-w", "--width", type=int, help="output width in characters")
    parser.add_argument("--loop", action="store_true", help="repeat a video forever")
    parser.add_argument("--once", action="store_true", help="play a GIF only once")
    parser.add_argument("--256", dest="use_256", action="store_true",
                        help="use 256 colors")
    args = parser.parse_args()
    source = " ".join(args.source)
    args.caption = ""

    if os.name == "nt":
        os.system("")  # enable ANSI escape codes on Windows
    # macOS Terminal.app may not support 24-bit color
    if (os.environ.get("TERM_PROGRAM") == "Apple_Terminal"
            and os.environ.get("COLORTERM") not in ("truecolor", "24bit")):
        args.use_256 = True

    require("PIL.Image", "Pillow")
    from PIL import Image

    with tempfile.TemporaryDirectory() as temp:
        path = os.path.expanduser(source)
        url = None
        if not args.search and source.startswith(("http://", "https://")):
            url = source
        elif args.search or not os.path.isfile(path):
            looks_like_path = (source.startswith((".", "~", "/")) or os.sep in source
                               or source.lower().endswith(MEDIA_TYPES))
            if looks_like_path and not args.search:
                sys.exit("[error] File not found: " + path)
            url, args.caption = search_klipy(source)
        if url:
            path = os.path.join(temp, "media")
            download(url, path)

        with open(path, "rb") as handle:
            head = handle.read(256).lstrip().lower()
        if head.startswith((b"<!doctype html", b"<html")):
            sys.exit("[error] This is a web page, not a media file. "
                     "Use a direct link to the image, GIF or video.")

        try:
            with Image.open(path) as probe:
                animated = getattr(probe, "is_animated", False)
        except Image.UnidentifiedImageError:  # not an image: try it as a video
            require("av", "av")
            play(lambda: video_frames(path), args.loop, args)
        else:
            if animated:
                play(lambda: picture_frames(path), not args.once, args)
            else:
                show_still(picture_frames(path), args)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as error:
        sys.exit(f"[error] Cannot display this file: {error}")
