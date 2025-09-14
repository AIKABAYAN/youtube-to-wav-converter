import pyperclip
import re

def get_url_from_clipboard():
    """
    Mengambil konten dari clipboard dan memvalidasinya sebagai URL YouTube.
    
    Returns:
        str: URL YouTube yang valid jika ditemukan, jika tidak None.
    """
    content = pyperclip.paste()
    # Pola regex sederhana untuk mencocokkan URL YouTube standar dan yang dipersingkat
    youtube_regex = (
        r'(https?://)?(www\.)?'
        r'(youtube|youtu|youtube-nocookie)\.(com|be)/'
        r'(watch\?v=|embed/|v/|.+\?v=)?([^&=%\?]{11})')
    
    match = re.search(youtube_regex, content)
    if match:
        # Mengembalikan URL yang cocok untuk memastikan kebersihan
        return match.group(0)
    return None