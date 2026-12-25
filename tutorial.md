Colored ASCII viewer for images, GIFs and videos.

Usage:
    curl -fsSL <script-url> | python3 - <file-or-url> [options]
    curl -fsSL <script-url> | python3 - <gif name> [options]     (KLIPY search)

Searching by name needs a free KLIPY API key from https://partner.klipy.com.
Put it in KLIPY_API_KEY below, set the KLIPY_API_KEY environment variable,
or paste it when asked (it is then saved for next time).

Options:
    --search        search KLIPY even if a file with that name exists
    -w, --width N   output width in characters (default: fit the terminal)
    --loop          repeat a video forever (GIFs already loop)
    --once          play a GIF only once
    --256           use 256 colors (for terminals without 24-bit color)

Press Ctrl+C to stop.
