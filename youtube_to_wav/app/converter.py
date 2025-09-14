from moviepy.editor import AudioFileClip
import os

def convert_to_wav(input_audio_path, output_wav_path):
    """
    Mengonversi berkas audio ke format WAV menggunakan MoviePy.
    
    Args:
        input_audio_path (str): Path ke berkas audio sumber.
        output_wav_path (str): Path untuk menyimpan berkas WAV yang dihasilkan.
        
    Returns:
        bool: True jika konversi berhasil, jika tidak False.
    """
    if not os.path.exists(input_audio_path):
        print(f"Error: Berkas input tidak ditemukan di '{input_audio_path}'")
        return False
        
    try:
        print(f"Mengonversi '{os.path.basename(input_audio_path)}' ke WAV...")
        audio_clip = AudioFileClip(input_audio_path)
        audio_clip.write_audiofile(output_wav_path, codec='pcm_s16le')
        audio_clip.close()
        
        # Hapus berkas audio perantara setelah konversi berhasil
        os.remove(input_audio_path)
        print("Berkas perantara dihapus.")
        
        return True
    except Exception as e:
        print(f"Error [MoviePy]: Gagal mengonversi ke WAV. {e}")
        return False