import os
import time
from . import clipboard_handler
from . import downloader
from . import converter

def run_pipeline():
    """
    Fungsi utama untuk menjalankan seluruh pipeline konversi.
    """
    print("="*50)
    print("Aplikasi Konverter YouTube ke WAV")
    print("Memantau clipboard untuk URL YouTube...")
    print("="*50)

    # Path relatif terhadap lokasi skrip
    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(base_dir, '..')
    output_dir = os.path.join(project_root, 'output')
    temp_dir = os.path.join(output_dir, 'temp')

    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(temp_dir, exist_ok=True)

    try:
        # 1. Akuisisi: Dapatkan URL dari clipboard
        youtube_url = clipboard_handler.get_url_from_clipboard()
        if not youtube_url:
            print("Tidak ada URL YouTube yang valid ditemukan di clipboard. Keluar.")
            return

        print(f"URL ditemukan: {youtube_url}")

        # 2. Pemrosesan: Unduh audio
        print("Memulai pengunduhan audio...")
        downloaded_file_path = downloader.download_best_audio(youtube_url, temp_dir)
        
        if not downloaded_file_path:
            print("Pengunduhan gagal. Membatalkan proses.")
            return
        
        print(f"Audio berhasil diunduh ke: {os.path.basename(downloaded_file_path)}")

        # 3. Transformasi: Konversi ke WAV
        filename_base, _ = os.path.splitext(os.path.basename(downloaded_file_path))
        output_wav_file = os.path.join(output_dir, f"{filename_base}.wav")
        
        success = converter.convert_to_wav(downloaded_file_path, output_wav_file)
        
        if success:
            print("\n" + "="*50)
            print("PROSES SELESAI!")
            print(f"Berkas WAV disimpan di: {output_wav_file}")
            print("="*50)
        else:
            print("\n" + "="*50)
            print("PROSES GAGAL saat konversi.")
            print("Periksa pesan kesalahan di atas untuk detail.")
            print("="*50)

    except Exception as e:
        print(f"\nTerjadi kesalahan yang tidak terduga: {e}")
        print("Pastikan semua dependensi (yt-dlp, MoviePy, FFmpeg, pyperclip) terinstal dengan benar.")

if __name__ == '__main__':
    # Untuk menjalankan skrip ini secara langsung dari dalam paket 'app'
    # Gunakan: python -m app.main
    run_pipeline()