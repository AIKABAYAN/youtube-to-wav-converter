import yt_dlp
import os

def download_best_audio(url, output_path):
    """
    Mengunduh aliran audio kualitas terbaik dari URL YouTube.
    
    Args:
        url (str): URL video YouTube.
        output_path (str): Direktori untuk menyimpan berkas audio yang diunduh.
        
    Returns:
        str: Path lengkap ke berkas audio yang diunduh, atau None jika gagal.
    """
    # Membuat path output jika belum ada
    os.makedirs(output_path, exist_ok=True)
    
    # Opsi untuk yt-dlp
    ydl_opts = {
        'format': 'bestaudio/best',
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
            info = ydl.extract_info(url, download=True)
            # yt-dlp dapat mengubah ekstensi setelah pasca-pemrosesan
            downloaded_file = ydl.prepare_filename(info)
            base, _ = os.path.splitext(downloaded_file)
            final_path = base + '.m4a' # Sesuai dengan preferredcodec
            
            if os.path.exists(final_path):
                return final_path
            else:
                # Fallback jika nama berkas tidak terduga
                return downloaded_file

    except yt_dlp.utils.DownloadError as e:
        print(f"Error [yt-dlp]: {e}")
        return None