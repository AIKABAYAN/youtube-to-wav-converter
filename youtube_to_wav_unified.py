"""
YouTube to WAV Converter - Unified Script

This is a single-file implementation of the YouTube to WAV converter
that combines all functionality from the modular version.
"""

import os
import re
import sys
import time

# Import error logger
from error_logger import log_error, log_info, log_warning

# Try to import required modules, with error handling
try:
    import pyperclip
    PYPERCLIP_AVAILABLE = True
except ImportError as e:
    PYPERCLIP_AVAILABLE = False
    log_warning("pyperclip not available. Clipboard functionality will not work.")
    log_error(e, context="Import pyperclip")
    
try:
    import yt_dlp
    YT_DLP_AVAILABLE = True
except ImportError as e:
    YT_DLP_AVAILABLE = False
    log_warning("yt-dlp not available. Download functionality will not work.")
    log_error(e, context="Import yt_dlp")
    
try:
    import moviepy
    from moviepy import AudioFileClip
    MOVIEPY_AVAILABLE = True
    log_info("MoviePy imported successfully")
except ImportError as e:
    MOVIEPY_AVAILABLE = False
    log_warning("moviepy not available. Conversion functionality will not work.")
    log_error(e, context="Import moviepy")

def get_url_from_clipboard():
    """
    Mengambil konten dari clipboard dan memvalidasinya sebagai URL YouTube.
    
    Returns:
        str: URL YouTube yang valid jika ditemukan, jika tidak None.
    """
    if not PYPERCLIP_AVAILABLE:
        log_warning("Clipboard functionality not available (pyperclip not installed)")
        return None
        
    try:
        content = pyperclip.paste()
        # Pola regex sederhana untuk mencocokkan URL YouTube standar dan yang dipersingkat
        youtube_regex = (
            r'(https?://)?(www\.)?'
            r'(youtube|youtu|youtube-nocookie)\.(com|be)/'
            r'(watch\?v=|embed/|v/|.+\?v=)?([^&=%\?]{11})')
        
        match = re.search(youtube_regex, content)
        if match:
            # Mengembalikan URL yang cocok untuk memastikan kebersihan
            url = match.group(0)
            log_info(f"Valid YouTube URL found in clipboard: {url}")
            return url
        else:
            log_info("No valid YouTube URL found in clipboard")
            return None
    except Exception as e:
        log_error(e, context="get_url_from_clipboard", extra_info={"content": content[:100] if 'content' in locals() else "Unavailable"})
        return None

def download_best_video(url, output_path):
    """
    Mengunduh video kualitas terbaik dari URL YouTube.
    
    Args:
        url (str): URL video YouTube.
        output_path (str): Direktori untuk menyimpan berkas video yang diunduh.
        
    Returns:
        str: Path lengkap ke berkas video yang diunduh, atau None jika gagal.
    """
    if not YT_DLP_AVAILABLE:
        log_warning("Download functionality not available (yt-dlp not installed)")
        return None
        
    # Membuat path output jika belum ada
    os.makedirs(output_path, exist_ok=True)
    
    # Opsi untuk yt-dlp - format string untuk mendapatkan video maksimum resolusi
    ydl_opts = {
        'format': 'bestvideo[ext=mp4][height<=?4320]+bestaudio[ext=m4a]/bestvideo[ext=mp4]+bestaudio/best[ext=mp4]/best',
        'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
        'noplaylist': True,
        'quiet': True,
        'merge_output_format': 'mp4',
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            log_info(f"Getting video information for URL: {url}")
            info = ydl.extract_info(url, download=True)
            downloaded_file = ydl.prepare_filename(info)
            
            if os.path.exists(downloaded_file):
                log_info(f"Video download completed successfully: {downloaded_file}")
                return downloaded_file
            else:
                # Fallback jika nama berkas tidak terduga
                log_info(f"Video download completed (alternative path): {downloaded_file}")
                return downloaded_file

    except yt_dlp.utils.DownloadError as e:
        log_error(e, context="yt-dlp video download", extra_info={"url": url, "output_path": output_path})
        return None
    except Exception as e:
        log_error(e, context="download_best_video", extra_info={"url": url, "output_path": output_path})
        return None

def download_best_audio(url, output_path):
    """
    Mengunduh aliran audio kualitas terbaik dari URL YouTube.
    
    Args:
        url (str): URL video YouTube.
        output_path (str): Direktori untuk menyimpan berkas audio yang diunduh.
        
    Returns:
        str: Path lengkap ke berkas audio yang diunduh, atau None jika gagal.
    """
    if not YT_DLP_AVAILABLE:
        log_warning("Download functionality not available (yt-dlp not installed)")
        return None
        
    # Membuat path output jika belum ada
    os.makedirs(output_path, exist_ok=True)
    
    # Opsi untuk yt-dlp
    ydl_opts = {
        'format': 'bestaudio[ext=m4a]/bestaudio/best',
        'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
        'noplaylist': True,
        'quiet': True,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'm4a', # Format perantara yang baik
        }],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            log_info(f"Getting video information for URL: {url}")
            info = ydl.extract_info(url, download=True)
            # yt-dlp dapat mengubah ekstensi setelah pasca-pemrosesan
            downloaded_file = ydl.prepare_filename(info)
            base, _ = os.path.splitext(downloaded_file)
            final_path = base + '.m4a' # Sesuai dengan preferredcodec
            
            if os.path.exists(final_path):
                log_info(f"Download completed successfully: {final_path}")
                return final_path
            else:
                # Fallback jika nama berkas tidak terduga
                log_info(f"Download completed (alternative path): {downloaded_file}")
                return downloaded_file

    except yt_dlp.utils.DownloadError as e:
        log_error(e, context="yt-dlp download", extra_info={"url": url, "output_path": output_path})
        return None
    except Exception as e:
        log_error(e, context="download_best_audio", extra_info={"url": url, "output_path": output_path})
        return None

def convert_to_wav(input_audio_path, output_wav_path):
    """
    Mengonversi berkas audio ke format WAV menggunakan MoviePy.
    
    Args:
        input_audio_path (str): Path ke berkas audio sumber.
        output_wav_path (str): Path untuk menyimpan berkas WAV yang dihasilkan.
        
    Returns:
        bool: True jika konversi berhasil, jika tidak False.
    """
    if not MOVIEPY_AVAILABLE:
        log_warning("Conversion functionality not available (moviepy not installed)")
        return False
        
    if not os.path.exists(input_audio_path):
        log_error(
            FileNotFoundError(f"Input file not found: {input_audio_path}"),
            context="convert_to_wav",
            extra_info={"input_audio_path": input_audio_path, "output_wav_path": output_wav_path}
        )
        return False
        
    try:
        log_info(f"Converting '{os.path.basename(input_audio_path)}' to WAV...")
        audio_clip = AudioFileClip(input_audio_path)
        audio_clip.write_audiofile(output_wav_path, codec='pcm_s16le', logger=None)
        audio_clip.close()
        
        # Hapus berkas audio perantara setelah konversi berhasil
        os.remove(input_audio_path)
        log_info("Berkas perantara dihapus.")
        
        return True
    except Exception as e:
        log_error(e, context="convert_to_wav", extra_info={
            "input_audio_path": input_audio_path,
            "output_wav_path": output_wav_path
        })
        return False

def run_pipeline():
    """
    Fungsi utama untuk menjalankan seluruh pipeline konversi.
    """
    print("="*50)
    print("Aplikasi Konverter YouTube ke WAV")
    print("Memantau clipboard untuk URL YouTube...")
    print("="*50)
    
    log_info("=== Starting YouTube to WAV conversion pipeline ===")

    # Path relatif terhadap lokasi skrip
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = r"C:\Users\SiKabayan\Documents\WavFileResult"
    temp_dir = os.path.join(output_dir, 'temp')

    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(temp_dir, exist_ok=True)
    
    log_info(f"Output directory: {output_dir}")
    log_info(f"Temp directory: {temp_dir}")

    try:
        # 1. Akuisisi: Dapatkan URL dari clipboard
        log_info("Step 1: Getting URL from clipboard")
        youtube_url = get_url_from_clipboard()
        if not youtube_url:
            log_warning("Tidak ada URL YouTube yang valid ditemukan di clipboard. Keluar.")
            print("Tidak ada URL YouTube yang valid ditemukan di clipboard. Keluar.")
            return

        print(f"URL ditemukan: {youtube_url}")
        log_info(f"URL found: {youtube_url}")

        # 2. Pemrosesan: Unduh video (maksimum resolusi)
        log_info("Step 2: Downloading video")
        print("Memulai pengunduhan video...")
        downloaded_file_path = download_best_video(youtube_url, temp_dir)
        
        if not downloaded_file_path:
            log_error(
                Exception("Video download failed"),
                context="run_pipeline",
                extra_info={"youtube_url": youtube_url}
            )
            print("Pengunduhan video gagal. Membatalkan proses.")
            return
        
        print(f"Video berhasil diunduh ke: {os.path.basename(downloaded_file_path)}")
        log_info(f"Video downloaded successfully: {os.path.basename(downloaded_file_path)}")

        # 3. Transformasi: Konversi ke WAV
        log_info("Step 3: Converting to WAV")
        filename_base, _ = os.path.splitext(os.path.basename(downloaded_file_path))
        output_wav_file = os.path.join(output_dir, f"{filename_base}.wav")
        
        success = convert_to_wav(downloaded_file_path, output_wav_file)
        
        if success:
            log_info(f"Conversion completed successfully: {output_wav_file}")
            print("\n" + "="*50)
            print("PROSES SELESAI!")
            print(f"Berkas WAV disimpan di: {output_wav_file}")
            print("="*50)
        else:
            log_error(
                Exception("Conversion failed"),
                context="run_pipeline",
                extra_info={
                    "downloaded_file_path": downloaded_file_path,
                    "output_wav_file": output_wav_file
                }
            )
            print("\n" + "="*50)
            print("PROSES GAGAL saat konversi.")
            print("Periksa pesan kesalahan di atas untuk detail.")
            print("="*50)

    except Exception as e:
        log_error(e, context="run_pipeline")
        print(f"\nTerjadi kesalahan yang tidak terduga: {e}")
        print("Pastikan semua dependensi (yt-dlp, MoviePy, FFmpeg, pyperclip) terinstal dengan benar.")

def main():
    """Main entry point"""
    log_info("Application started")
    
    # Check if dependencies are available
    missing_deps = []
    if not PYPERCLIP_AVAILABLE:
        missing_deps.append("pyperclip")
    if not YT_DLP_AVAILABLE:
        missing_deps.append("yt-dlp")
    if not MOVIEPY_AVAILABLE:
        missing_deps.append("moviepy")
    
    if missing_deps:
        log_warning(f"Missing dependencies: {', '.join(missing_deps)}")
        print("Peringatan: Dependensi berikut tidak tersedia:")
        for dep in missing_deps:
            print(f"  - {dep}")
        print("\nUntuk menginstal semua dependensi, jalankan:")
        print("  pip install pyperclip yt-dlp moviepy")
        print()
    
    # Run the pipeline
    try:
        run_pipeline()
        log_info("Application completed successfully")
    except Exception as e:
        log_error(e, context="main")
        raise

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        log_error(e, context="__main__")
        print(f"Fatal error: {e}")
        sys.exit(1)