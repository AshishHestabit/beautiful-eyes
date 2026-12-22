
import cv2
import numpy as np
import pygame
import random
import sys

# --- Configuration ---
VIDEO_PATH = "videos/MicrosoftTeams-video.mp4"   # Path to your video file
COLS = 140                # Number of ASCII characters horizontally
CELL_W = 8                # Width of each character cell (pixels)
CELL_H = 12               # Height of each character cell (pixels)
FONT_SIZE = 12
WINDOW_SCALE = 0.75       # Window size as a fraction of the display
FPS = 30
INTRO_DURATION = 2.5      # Seconds for the scatter-to-eyes intro animation

# Dark-to-bright ASCII characters
ASCII_CHARS = " .:-=+*#%@"


def load_video_frames(path, cols, rows):
    """Loads video frames, computes a global contrast range, and maps them to ASCII."""
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        print(f"Error: Could not open video '{path}'")
        sys.exit(1)

    raw_frames = []
    target_aspect = (cols * CELL_W) / (rows * CELL_H)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # Center-crop the frame so it covers the whole screen (no black bars)
        h, w = gray.shape
        if w / h > target_aspect:
            new_w = int(h * target_aspect)
            x0 = (w - new_w) // 2
            gray = gray[:, x0:x0 + new_w]
        else:
            new_h = int(w / target_aspect)
            y0 = (h - new_h) // 2
            gray = gray[y0:y0 + new_h, :]

        small = cv2.resize(gray, (cols, rows), interpolation=cv2.INTER_AREA)
        raw_frames.append(small.astype(np.float32))

    cap.release()

    if not raw_frames:
        print("Error: No frames found in video.")
        sys.exit(1)

    # Fixed contrast range for the whole video (prevents flickering)
    stack = np.stack(raw_frames, axis=0)
    lo, hi = np.percentile(stack, 5), np.percentile(stack, 95)
    if hi - lo < 1e-5:
        hi = lo + 1.0

    ascii_frames = []
    num_chars = len(ASCII_CHARS) - 1

    for frame in raw_frames:
        normalized = np.clip((frame - lo) / (hi - lo), 0.0, 1.0)
        indices = (normalized * num_chars).astype(np.int32)
        ascii_frames.append(indices)

    return ascii_frames


def main():
    pygame.init()
    # Windowed, sized to 75% of the display
    desk_w, desk_h = pygame.display.get_desktop_sizes()[0]
    screen = pygame.display.set_mode((int(desk_w * WINDOW_SCALE), int(desk_h * WINDOW_SCALE)))
    win_w, win_h = screen.get_size()

    # Fit as many character cells as the screen holds
    cols = win_w // CELL_W
    rows = win_h // CELL_H
    off_x = (win_w - cols * CELL_W) // 2
    off_y = (win_h - rows * CELL_H) // 2

    print("Loading and processing video frames...")
    ascii_frames = load_video_frames(VIDEO_PATH, cols, rows)
    pygame.display.set_caption("Beautiful Eyes")
    clock = pygame.time.Clock()

    # Load a monospace font
    font = pygame.font.SysFont("consolas,courier,monospace", FONT_SIZE, bold=True)

    # Pre-render each ASCII character surface for fast drawing
    char_surfaces = [
        font.render(ch, True, (240, 240, 240)) for ch in ASCII_CHARS
    ]

    # Prepare random starting positions for the intro scatter animation
    first_frame = ascii_frames[0]
    particles = []
    for r in range(rows):
        for c in range(cols):
            char_idx = first_frame[r, c]
            if char_idx == 0:  # Skip blank space characters
                continue
            target_x = off_x + c * CELL_W
            target_y = off_y + r * CELL_H
            start_x = random.randint(-50, win_w + 50)
            start_y = random.randint(-50, win_h + 50)
            particles.append((start_x, start_y, target_x, target_y, char_idx))

    running = True
    frame_idx = 0
    elapsed = 0.0

    while running:
        dt = clock.tick(FPS) / 1000.0
        elapsed += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        screen.fill((5, 5, 5))  # Near-black background

        if elapsed < INTRO_DURATION:
            # Ease-out cubic interpolation for the scatter-to-target intro
            t = min(elapsed / INTRO_DURATION, 1.0)
            ease = 1 - (1 - t) ** 3

            for sx, sy, tx, ty, char_idx in particles:
                x = sx + (tx - sx) * ease
                y = sy + (ty - sy) * ease
                screen.blit(char_surfaces[char_idx], (int(x), int(y)))
        else:
            # Play the looping ASCII video
            grid = ascii_frames[frame_idx]
            for r in range(rows):
                y = off_y + r * CELL_H
                row_data = grid[r]
                for c in range(cols):
                    char_idx = row_data[c]
                    if char_idx > 0:
                        screen.blit(char_surfaces[char_idx], (off_x + c * CELL_W, y))

            frame_idx = (frame_idx + 1) % len(ascii_frames)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()

