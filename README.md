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

### Prerequisites

Before installing the application, ensure you have the following:

1. **Python 3.7 or higher** - [Download Python](https://www.python.org/downloads/)
2. **Git** - [Download Git](https://git-scm.com/downloads) (for cloning the repository)
3. **FFmpeg** - Will be installed automatically during setup

### Quick Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/AIKabayan/youtube-to-wav-converter.git
   cd youtube-to-wav-converter
   ```

2. **Run the setup script:**
   ```bash
   setup.bat
   ```
   
   This will automatically:
   - Install Miniconda (if not already installed)
   - Create a virtual environment
   - Install all required Python packages
   - Install FFmpeg

3. **Run the application:**
   ```bash
   run.bat
   ```

### Manual Installation

If you prefer to install manually:

1. **Create a virtual environment (optional but recommended):**
   ```bash
   python -m venv youtube_converter_env
   youtube_converter_env\\Scripts\\activate
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install FFmpeg:**
   - Download from [FFmpeg official website](https://ffmpeg.org/download.html)
   - Add FFmpeg to your system PATH

## Usage

### GUI Version

Run the GUI version for a user-friendly interface with options to:
- Download MP4 videos at maximum resolution
- Convert to MP3
- Extract vocal/instrumental tracks

```bash
python youtube_to_wav_gui.py
```

**GUI Features:**
- Paste YouTube URL from clipboard
- Select download directory
- Choose to download MP4 video
- Choose to convert to MP3
- Choose to extract vocal and instrumental tracks
- Progress bars for downloads and conversions
- Detailed logging

### Unified Version

Run the unified version for a streamlined command-line experience that automatically:
- Detects YouTube URLs from clipboard
- Downloads the video at maximum resolution
- Converts to WAV format

```bash
python youtube_to_wav_unified.py
```

**Unified Features:**
- Automatic clipboard monitoring
- One-click operation
- Clean WAV output
- Minimal user interaction required

## Library Dependencies

This application relies on several powerful Python libraries:

### Core Libraries
- **yt-dlp** - Advanced YouTube video downloader with maximum quality support
- **moviepy** - Video and audio editing library for format conversion
- **pyperclip** - Cross-platform clipboard access for URL detection
- **demucs** - State-of-the-art audio source separation for vocal/instrumental extraction
- **torch** - Deep learning framework required by Demucs
- **torchaudio** - Audio processing library for PyTorch

### GUI Libraries
- **tkinter** - Standard Python interface to Tcl/Tk for GUI creation
- **ttk** - Themed Tkinter widgets for modern appearance

### System Libraries
- **FFmpeg** - Comprehensive multimedia framework for audio/video processing
- **numpy** - Fundamental package for scientific computing
- **scipy** - Scientific and technical computing library

### Development Libraries
- **setuptools** - Package development process library
- **wheel** - Built-package format for Python

### Installation Versions
All dependencies are automatically installed with compatible versions as specified in `requirements.txt`:
```
yt-dlp>=2025.9.5
moviepy>=1.0.3
pyperclip>=1.8.2
demucs>=4.0.0
torch>=2.4.0
torchaudio>=2.4.0
numpy>=1.24.3
scipy>=1.10.1
setuptools>=68.0.0
wheel>=0.41.0
```

## Configuration

### Output Directory
By default, files are saved to:
```
C:\\Users\\[Username]\\Documents\\WavFileResult
```

You can change this in the GUI version by selecting a different directory.

### Temporary Files
Temporary files are stored in:
```
C:\\Users\\[Username]\\Documents\\WavFileResult\\temp
```

These are automatically cleaned up after conversion.

## Troubleshooting

### Common Issues

1. **"Module not found" errors:**
   - Ensure you've run `setup.bat` or installed dependencies manually
   - Activate your virtual environment if you're using one

2. **FFmpeg not found:**
   - Run `setup.bat` to automatically install FFmpeg
   - Or manually add FFmpeg to your system PATH

3. **Download fails:**
   - Check your internet connection
   - Ensure the YouTube URL is valid and accessible
   - Some videos may have restrictions that prevent downloading

4. **Conversion fails:**
   - Ensure sufficient disk space is available
   - Check that antivirus software isn't blocking the process

### Error Logs
Detailed error logs are saved to:
```
logs/app.log
```

## Maximum Resolution Download

The application is configured to download YouTube videos at the highest available resolution with the format string:
```
'bestvideo[ext=mp4][height<=?4320]+bestaudio[ext=m4a]/bestvideo[ext=mp4]+bestaudio/best[ext=mp4]/best'
```

This ensures:
- Downloads MP4 video at resolutions up to 4320p (8K) when available
- Combines with high-quality M4A audio
- Has appropriate fallbacks for different format combinations

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- Thanks to the yt-dlp team for their excellent YouTube downloading library
- Thanks to Facebook Research for the Demucs audio separation model
- Thanks to the MoviePy developers for the video processing library