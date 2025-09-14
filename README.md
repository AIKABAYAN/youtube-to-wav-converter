# YouTube to WAV Converter

A powerful Python application that converts YouTube videos to WAV audio files with additional features like MP4 downloading, MP3 conversion, and vocal/instrumental track separation.

## Features

- Download YouTube videos in maximum resolution MP4 format
- Convert videos to high-quality WAV audio files
- Convert videos to MP3 format
- Extract vocal and instrumental tracks using Demucs
- GUI and command-line interfaces
- Automatic clipboard URL detection
- Progress tracking for downloads and conversions
- Comprehensive error logging

## Installation

1. Clone or download this repository
2. Run `setup.bat` to install dependencies
3. Run `run.bat` to start the application

## Requirements

- Python 3.7+
- FFmpeg
- Conda (recommended)

## Usage

### GUI Version
Run the GUI version for a user-friendly interface with options to:
- Download MP4 videos
- Convert to MP3
- Extract vocal/instrumental tracks

### Unified Version
Run the unified version for a streamlined command-line experience that automatically:
- Detects YouTube URLs from clipboard
- Downloads the video
- Converts to WAV format

## Dependencies

All dependencies are automatically installed via the setup script:
- yt-dlp
- moviepy
- pyperclip
- demucs
- tkinter (usually included with Python)

## License

This project is licensed under the MIT License - see the LICENSE file for details.