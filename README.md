# screen-agent

A small macOS screen-inspection toolkit. `eyes.py` can capture screenshots, enumerate accessible controls in the frontmost app, render a coordinate grid, and capture an image for vision workflows. `main.py` exposes these actions through a command-line interface.

## Requirements

- macOS (the project uses `AppKit`, `ApplicationServices`, `Quartz`, and the `screencapture` command)
- Python 3
- PyObjC frameworks providing `AppKit`, `ApplicationServices`, and `Quartz`
- Pillow (needed for coordinate-grid and vision captures)

Grant the terminal or Python process **Accessibility** permission for control discovery and **Screen Recording** permission for screenshots in System Settings → Privacy & Security.

## Usage

Run commands from the repository directory:

```bash
python3 main.py --help
python3 main.py screenshot --output /tmp/screen.png
python3 main.py elements --max-depth 14
python3 main.py grid --output /tmp/grid.png --step 100
python3 main.py vision --output /tmp/vision.png
```

`elements` prints the frontmost application's accessible controls as JSON. The capture commands print their output path (and screen dimensions where applicable).
