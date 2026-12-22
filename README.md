# Eyes Project

Plays a video as animated ASCII art in a Pygame window. On start, the characters scatter across the screen and fly into place to form the first frame (the "eyes"). The video then loops as ASCII.

## How it works

1. Each video frame is converted to grayscale and center-cropped to the window's aspect ratio.
2. The frame is downscaled to one pixel per character cell.
3. Brightness is mapped to the characters ` .:-=+*#%@` using a single contrast range for the whole video, which prevents flickering.
4. Pygame draws the characters. The intro animation uses an ease-out cubic transition.

## Requirements

- Python 3
- Dependencies in [requirements.txt](requirements.txt): numpy, opencv-python, pygame

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

Put your video in the `videos/` folder, then run:

```bash
python code.py
```

Press **Esc** or close the window to quit.

## Configuration

Edit the constants at the top of [code.py](code.py):

| Setting | Default | Description |
|---|---|---|
| `VIDEO_PATH` | `videos/MicrosoftTeams-video.mp4` | Path to the source video |
| `CELL_W` / `CELL_H` | `8` / `12` | Size of each character cell in pixels |
| `FONT_SIZE` | `12` | Font size |
| `WINDOW_SCALE` | `0.75` | Window size as a fraction of the display |
| `FPS` | `30` | Playback frame rate |
| `INTRO_DURATION` | `2.5` | Length of the scatter-to-eyes intro, in seconds |
| `ASCII_CHARS` | `" .:-=+*#%@"` | Characters from dark to bright |

## Notes

- All frames are processed before playback starts, so long or high-resolution videos take longer to load and use more memory.
- The `COLS` constant is unused. The column count comes from the window width divided by `CELL_W`.
