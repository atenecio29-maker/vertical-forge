# VerticalForge

Automated CLI pipeline built in Python to generate ready-to-publish **9:16 vertical videos** (Facebook Reels, YouTube Shorts, TikTok) from static images and voiceover audio, featuring automatic AI-powered captions.

## Features
- **Smart 9:16 Auto-Crop:** Automatically scales and center-crops images to `1080x1920` without aspect-ratio distortion.
- **Dynamic Motion:** Applies a subtle Ken Burns zoom effect across every frame to maintain viewer retention.
- **AI Subtitles:** Transcribes voiceovers locally using OpenAI Whisper and burns high-contrast, styled captions onto the safe zone.
- **Broadcast-Ready Export:** Renders H.264 MP4 (`30 fps`, AAC audio with smooth fade-out).

## Prerequisites
- Python 3.10+
- FFmpeg installed and added to your system PATH.

## Installation

    git clone https://github.com/atenecio29-maker/vertical-forge.git
    cd vertical-forge
    pip install -r requirements.txt

## Usage

Place your scene images (`.jpg`, `.png`, `.webp`) in a folder and prepare your voiceover track (`.mp3` or `.wav`):

    python forge.py --images ./assets/scenes --audio ./assets/voiceover.mp3 --output ./output/final_reel.mp4 --lang es --model base

### CLI Arguments
- `--images`: Directory containing input images (sorted alphabetically) — Required
- `--audio`: Path to voiceover or background audio file — Required
- `--output`: Output `.mp4` file path (default: `output/reel.mp4`)
- `--lang`: Spoken language code for Whisper transcription (`es`, `en`, etc.) (default: `es`)
- `--model`: Whisper model size (`tiny`, `base`, `small`, `medium`) (default: `base`)
- `--font`: Path to a custom `.ttf` font file (default: `arial.ttf`)

## License
MIT License - see LICENSE for details.
