"""
YouTube to WAV Converter - Desktop GUI Application

A simple GUI application for converting YouTube videos to WAV audio files.
"""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading

# Import error logger
from error_logger import log_error, log_info, log_warning

# Try to import required modules, with error handling
try:
    import pyperclip
    PYPERCLIP_AVAILABLE = True
    log_info("pyperclip imported successfully")
except ImportError as e:
    PYPERCLIP_AVAILABLE = False
    log_warning("pyperclip not available")
    log_error(e, context="Import pyperclip")
    
try:
    import yt_dlp
    YT_DLP_AVAILABLE = True
    log_info("yt-dlp imported successfully")
except ImportError as e:
    YT_DLP_AVAILABLE = False
    log_warning("yt-dlp not available")
    log_error(e, context="Import yt-dlp")
    
try:
    import moviepy
    from moviepy import AudioFileClip
    MOVIEPY_AVAILABLE = True
    log_info("moviepy imported successfully")
except ImportError as e:
    MOVIEPY_AVAILABLE = False
    log_warning("moviepy not available")
    log_error(e, context="Import moviepy")

try:
    import torch
    from demucs.separate import main as demucs_main
    DEMUCS_AVAILABLE = True
    log_info("demucs imported successfully")
except ImportError as e:
    DEMUCS_AVAILABLE = False
    log_warning("demucs not available")
    log_error(e, context="Import demucs")

class YouTubeToWavApp:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube to WAV Converter")
        self.root.geometry("600x550")
        self.root.resizable(True, True)
        
        log_info("Initializing YouTubeToWavApp")
        
        # Create variables
        self.url_var = tk.StringVar()
        self.save_dir_var = tk.StringVar(value=r"C:\Users\SiKabayan\Documents\WavFileResult")
        self.status_var = tk.StringVar(value="Ready")
        self.download_mp4_var = tk.BooleanVar(value=True)  # Default to checked
        self.convert_to_mp3_var = tk.BooleanVar(value=True)  # Default to checked
        self.extract_vocals_var = tk.BooleanVar(value=True)  # Default to checked
        self.extract_instrumentals_var = tk.BooleanVar(value=True)  # Default to checked
        
        # Progress tracking
        self.current_progress = 0
        self.max_progress = 100
        
        # Create UI
        self.create_widgets()
        
        # Check dependencies
        self.check_dependencies()
        
    def create_widgets(self):
        log_info("Creating GUI widgets")
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # URL Entry
        ttk.Label(main_frame, text="YouTube URL:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.url_entry = ttk.Entry(main_frame, textvariable=self.url_var, width=50)
        self.url_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        
        # Paste button
        ttk.Button(main_frame, text="Paste", command=self.paste_url).grid(row=0, column=2, pady=5, padx=(5, 0))
        
        # Save directory
        ttk.Label(main_frame, text="Save to:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.save_dir_entry = ttk.Entry(main_frame, textvariable=self.save_dir_var, width=50)
        self.save_dir_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        
        # Browse button
        ttk.Button(main_frame, text="Browse", command=self.browse_directory).grid(row=1, column=2, pady=5, padx=(5, 0))
        
        # Format selection checkboxes
        self.mp4_checkbox = ttk.Checkbutton(main_frame, text="Download MP4 video (default)", variable=self.download_mp4_var)
        self.mp4_checkbox.grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=5)
        
        self.mp3_checkbox = ttk.Checkbutton(main_frame, text="Convert to MP3", variable=self.convert_to_mp3_var)
        self.mp3_checkbox.grid(row=3, column=0, columnspan=3, sticky=tk.W, pady=5)
        
        # Extraction checkboxes
        self.vocal_checkbox = ttk.Checkbutton(main_frame, text="Extract vocals (_vocal.mp3) (default)", variable=self.extract_vocals_var)
        self.vocal_checkbox.grid(row=4, column=0, columnspan=3, sticky=tk.W, pady=5)
        
        self.instrumental_checkbox = ttk.Checkbutton(main_frame, text="Extract instrumentals (_instr.mp3) (default)", variable=self.extract_instrumentals_var)
        self.instrumental_checkbox.grid(row=5, column=0, columnspan=3, sticky=tk.W, pady=5)
        
        # Download button
        self.download_button = ttk.Button(main_frame, text="Download and Convert", command=self.start_download)
        self.download_button.grid(row=6, column=0, columnspan=3, pady=20)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Progress percentage label
        self.progress_label = ttk.Label(main_frame, text="")
        self.progress_label.grid(row=8, column=0, columnspan=3, pady=0)
        
        # Status label
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var)
        self.status_label.grid(row=8, column=0, columnspan=3, pady=5)
        
        # Log area
        ttk.Label(main_frame, text="Log:").grid(row=9, column=0, sticky=tk.W, pady=(10, 5))
        self.log_text = scrolledtext.ScrolledText(main_frame, height=15, width=70)
        self.log_text.grid(row=10, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Configure row weights for resizing
        main_frame.rowconfigure(10, weight=1)
        
        # Add tag for error messages
        self.log_text.tag_config("error", foreground="red")
        
    def check_dependencies(self):
        log_info("Checking dependencies")
        missing_deps = []
        if not PYPERCLIP_AVAILABLE:
            missing_deps.append("pyperclip")
        if not YT_DLP_AVAILABLE:
            missing_deps.append("yt-dlp")
        if not MOVIEPY_AVAILABLE:
            missing_deps.append("moviepy")
        if not DEMUCS_AVAILABLE:
            missing_deps.append("demucs")
            
        if missing_deps:
            error_msg = "Missing dependencies:\n" + "\n".join(missing_deps)
            error_msg += "\n\nPlease install them using:\npip install " + " ".join(missing_deps)
            log_error(
                Exception(f"Missing dependencies: {', '.join(missing_deps)}"),
                context="check_dependencies"
            )
            messagebox.showerror("Missing Dependencies", error_msg)
            self.log(f"ERROR: Missing dependencies: {', '.join(missing_deps)}", "error")
            self.download_button.config(state="disabled")
            
    def paste_url(self):
        """Paste URL from clipboard to the entry field"""
        log_info("Pasting URL from clipboard")
        if PYPERCLIP_AVAILABLE:
            try:
                clipboard_content = pyperclip.paste()
                self.url_var.set(clipboard_content)
                log_info(f"URL pasted from clipboard: {clipboard_content[:50]}...")
            except Exception as e:
                log_error(e, context="paste_url")
                messagebox.showerror("Error", f"Failed to paste from clipboard: {str(e)}")
        else:
            log_warning("Pyperclip not available for paste operation")
            messagebox.showerror("Error", "Pyperclip not available")
            
    def browse_directory(self):
        """Open directory dialog to select save location"""
        log_info("Opening directory browser")
        directory = filedialog.askdirectory(initialdir=self.save_dir_var.get())
        if directory:
            self.save_dir_var.set(directory)
            log_info(f"Directory selected: {directory}")
            
    def log(self, message, tag=None):
        """Add message to log area"""
        log_info(f"GUI Log: {message}")
        # Handle encoding issues
        try:
            self.log_text.insert(tk.END, message + "\n", tag)
        except UnicodeEncodeError as e:
            log_error(e, context="log", extra_info={"message": message[:50]})
            # If there's an encoding issue, try to encode as utf-8
            safe_message = message.encode('utf-8', errors='ignore').decode('utf-8')
            self.log_text.insert(tk.END, safe_message + "\n", tag)
        self.log_text.see(tk.END)
        self.root.update_idletasks()
        
    def update_status(self, message):
        """Update status label"""
        log_info(f"Status update: {message}")
        # Handle encoding issues
        try:
            self.status_var.set(message)
        except UnicodeEncodeError as e:
            log_error(e, context="update_status", extra_info={"message": message[:50]})
            # If there's an encoding issue, try to encode as utf-8
            safe_message = message.encode('utf-8', errors='ignore').decode('utf-8')
            self.status_var.set(safe_message)
        self.root.update_idletasks()
        
    def download_best_video(self, url, output_path):
        """
        Download best video from YouTube URL with progress tracking
        """
        log_info(f"Starting download of video from URL: {url}")
        if not YT_DLP_AVAILABLE:
            log_error(
                Exception("yt-dlp not available"),
                context="download_best_video"
            )
            self.log("ERROR: yt-dlp not available", "error")
            return None
            
        # Create output path if it doesn't exist
        os.makedirs(output_path, exist_ok=True)
        
        # Progress tracking function for yt-dlp
        def progress_hook(d):
            try:
                if d['status'] == 'downloading':
                    # Switch to determinate progress bar if not already
                    if self.progress['mode'] != 'determinate':
                        self.progress.stop()
                        self.progress.config(mode='determinate', maximum=100, value=0)
                    
                    # Calculate percentage
                    if '_percent_str' in d:
                        try:
                            # Extract percentage from the string (e.g., "  5.5%")
                            percent_str = d['_percent_str'].strip().replace('%', '')
                            # Remove ANSI escape codes if present
                            import re
                            percent_str = re.sub(r'\x1b\[[0-9;]*m', '', percent_str)
                            percent = float(percent_str)
                            self.progress['value'] = percent
                            self.progress_label.config(text=f"{int(percent)}%")
                        except Exception as e:
                            log_error(e, context="progress_hook", extra_info={"percent_str": d.get('_percent_str', 'N/A')})
                            self.log(f"Progress tracking error: {str(e)}", "error")
                    self.root.update_idletasks()
                elif d['status'] == 'finished':
                    # Reset progress bar to indeterminate
                    self.progress.config(mode='indeterminate')
                    self.progress_label.config(text="Processing...")
            except Exception as e:
                log_error(e, context="progress_hook")
                self.log(f"Progress hook error: {str(e)}", "error")
                import traceback
                self.log(f"Progress hook traceback: {traceback.format_exc()}", "error")

        # yt-dlp options with progress hook for MP4 download
        ydl_opts = {
            'format': 'bestvideo[ext=mp4][height<=?4320]+bestaudio[ext=m4a]/bestvideo[ext=mp4]+bestaudio/best[ext=mp4]/best',
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'noplaylist': True,
            'quiet': True,
            'no_warnings': False,
            'progress_hooks': [progress_hook],
            'merge_output_format': 'mp4',
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                self.log("Getting video information...")
                info = ydl.extract_info(url, download=False)
                title = info.get('title', 'Unknown')
                self.update_status(f"Downloading: {title}")
                self.log(f"Downloading: {title}")
                
                # Start download
                ydl.download([url])
                
                # Get the downloaded file path
                downloaded_file = ydl.prepare_filename(info)
                
                if os.path.exists(downloaded_file):
                    self.log(f"Downloaded file: {downloaded_file}")
                    log_info(f"Video download completed successfully: {downloaded_file}")
                    return downloaded_file
                else:
                    log_error(
                        Exception(f"Downloaded file not found: {downloaded_file}"),
                        context="download_best_video"
                    )
                    self.log(f"ERROR: Downloaded file not found: {downloaded_file}", "error")
                    return None

        except yt_dlp.utils.DownloadError as e:
            log_error(e, context="yt-dlp video download", extra_info={"url": url, "output_path": output_path})
            self.log(f"ERROR [yt-dlp]: {str(e)}", "error")
            # Reset progress bar to indeterminate on error
            self.progress.config(mode='indeterminate')
            self.progress_label.config(text="")
            import traceback
            self.log(f"yt-dlp traceback: {traceback.format_exc()}", "error")
            return None
        except Exception as e:
            log_error(e, context="download_best_video", extra_info={"url": url, "output_path": output_path})
            self.log(f"ERROR: {str(e)}", "error")
            # Reset progress bar to indeterminate on error
            self.progress.config(mode='indeterminate')
            self.progress_label.config(text="")
            import traceback
            self.log(f"Download traceback: {traceback.format_exc()}", "error")
            return None
            
    def download_best_audio(self, url, output_path):
        """
        Download best audio from YouTube URL with progress tracking
        """
        log_info(f"Starting download of audio from URL: {url}")
        if not YT_DLP_AVAILABLE:
            log_error(
                Exception("yt-dlp not available"),
                context="download_best_audio"
            )
            self.log("ERROR: yt-dlp not available", "error")
            return None
            
        # Create output path if it doesn't exist
        os.makedirs(output_path, exist_ok=True)
        
        # Progress tracking function for yt-dlp
        def progress_hook(d):
            try:
                if d['status'] == 'downloading':
                    # Switch to determinate progress bar if not already
                    if self.progress['mode'] != 'determinate':
                        self.progress.stop()
                        self.progress.config(mode='determinate', maximum=100, value=0)
                    
                    # Calculate percentage
                    if '_percent_str' in d:
                        try:
                            # Extract percentage from the string (e.g., "  5.5%")
                            percent_str = d['_percent_str'].strip().replace('%', '')
                            # Remove ANSI escape codes if present
                            import re
                            percent_str = re.sub(r'\x1b\[[0-9;]*m', '', percent_str)
                            percent = float(percent_str)
                            self.progress['value'] = percent
                            self.progress_label.config(text=f"{int(percent)}%")
                        except Exception as e:
                            log_error(e, context="progress_hook", extra_info={"percent_str": d.get('_percent_str', 'N/A')})
                            self.log(f"Progress tracking error: {str(e)}", "error")
                    self.root.update_idletasks()
                elif d['status'] == 'finished':
                    # Reset progress bar to indeterminate
                    self.progress.config(mode='indeterminate')
                    self.progress_label.config(text="Processing...")
            except Exception as e:
                log_error(e, context="progress_hook")
                self.log(f"Progress hook error: {str(e)}", "error")
                import traceback
                self.log(f"Progress hook traceback: {traceback.format_exc()}", "error")

        # yt-dlp options with progress hook
        ydl_opts = {
            'format': 'bestaudio[ext=m4a]/bestaudio/best',
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'noplaylist': True,
            'quiet': True,
            'no_warnings': False,
            'progress_hooks': [progress_hook],
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'm4a',
            }],
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                self.log("Getting video information...")
                info = ydl.extract_info(url, download=False)
                title = info.get('title', 'Unknown')
                self.update_status(f"Downloading: {title}")
                self.log(f"Downloading: {title}")
                
                # Start download
                ydl.download([url])
                
                # Get the downloaded file path
                downloaded_file = ydl.prepare_filename(info)
                base, _ = os.path.splitext(downloaded_file)
                final_path = base + '.m4a'
                
                if os.path.exists(final_path):
                    self.log(f"Downloaded file: {final_path}")
                    log_info(f"Download completed successfully: {final_path}")
                    return final_path
                else:
                    self.log(f"Downloaded file (alternative): {downloaded_file}")
                    log_info(f"Download completed (alternative path): {downloaded_file}")
                    return downloaded_file

        except yt_dlp.utils.DownloadError as e:
            log_error(e, context="yt-dlp download", extra_info={"url": url, "output_path": output_path})
            self.log(f"ERROR [yt-dlp]: {str(e)}", "error")
            # Reset progress bar to indeterminate on error
            self.progress.config(mode='indeterminate')
            self.progress_label.config(text="")
            import traceback
            self.log(f"yt-dlp traceback: {traceback.format_exc()}", "error")
            return None
        except Exception as e:
            log_error(e, context="download_best_audio", extra_info={"url": url, "output_path": output_path})
            self.log(f"ERROR: {str(e)}", "error")
            # Reset progress bar to indeterminate on error
            self.progress.config(mode='indeterminate')
            self.progress_label.config(text="")
            import traceback
            self.log(f"Download traceback: {traceback.format_exc()}", "error")
            return None
            
    def extract_audio_stems(self, input_audio_path, output_directory, base_filename):
        """
        Extract vocals and instrumentals from audio file using Demucs
        """
        log_info(f"Starting audio stem extraction for: {input_audio_path}")
        if not DEMUCS_AVAILABLE:
            log_error(
                Exception("Demucs not available for audio separation"),
                context="extract_audio_stems"
            )
            self.log("ERROR: Demucs not available for audio separation", "error")
            return False
            
        try:
            self.update_status("Extracting audio stems...")
            self.log("Extracting audio stems using Demucs...")
            
            # Show processing message
            self.progress.config(mode='indeterminate')
            self.progress.start()
            self.progress_label.config(text="Processing...")
            
            # Import demucs modules
            from demucs.separate import main as demucs_main
            
            # Create output directory for demucs
            demucs_output_dir = os.path.join(output_directory, "demucs_output")
            os.makedirs(demucs_output_dir, exist_ok=True)
            
            # Save original sys.argv
            import sys
            original_argv = sys.argv.copy()
            
            try:
                # Set up demucs arguments
                sys.argv = [
                    'demucs',
                    '--two-stems', 'vocals',
                    '-o', demucs_output_dir,
                    input_audio_path
                ]
                
                # Run demucs separation
                demucs_main()
                
                # Restore original sys.argv
                sys.argv = original_argv
                
                # Look for the separated files in the output directory
                # Demucs creates a structure like: demucs_output/htdemucs/filename/vocals.wav and no_vocals.wav
                demucs_model_dir = os.path.join(demucs_output_dir, "htdemucs")
                
                if os.path.exists(demucs_model_dir):
                    # Get the subdirectory name (usually the filename without extension)
                    subdirs = [d for d in os.listdir(demucs_model_dir) if os.path.isdir(os.path.join(demucs_model_dir, d))]
                    
                    if subdirs:
                        success = True
                        
                        # Extract vocals if requested
                        if self.extract_vocals_var.get():
                            vocals_file = os.path.join(demucs_model_dir, subdirs[0], "vocals.wav")
                            output_vocals_file = os.path.join(output_directory, f"{base_filename}_vocal.wav")
                            
                            if os.path.exists(vocals_file):
                                import shutil
                                shutil.copy2(vocals_file, output_vocals_file)
                                self.log(f"Vocals extracted successfully: {output_vocals_file}")
                                log_info(f"Vocals extracted successfully: {output_vocals_file}")
                            else:
                                self.log("ERROR: Vocals file not found", "error")
                                log_error(
                                    FileNotFoundError("Vocals file not found"),
                                    context="extract_audio_stems",
                                    extra_info={"expected_path": vocals_file}
                                )
                                success = False
                        
                        # Extract instrumentals if requested
                        if self.extract_instrumentals_var.get():
                            instr_file = os.path.join(demucs_model_dir, subdirs[0], "no_vocals.wav")
                            output_instr_file = os.path.join(output_directory, f"{base_filename}_instr.wav")
                            
                            if os.path.exists(instr_file):
                                import shutil
                                shutil.copy2(instr_file, output_instr_file)
                                self.log(f"Instrumentals extracted successfully: {output_instr_file}")
                                log_info(f"Instrumentals extracted successfully: {output_instr_file}")
                            else:
                                self.log("ERROR: Instrumentals file not found", "error")
                                log_error(
                                    FileNotFoundError("Instrumentals file not found"),
                                    context="extract_audio_stems",
                                    extra_info={"expected_path": instr_file}
                                )
                                success = False
                            
                        # Stop progress indicator when done
                        self.progress.stop()
                        self.progress.config(mode='indeterminate')
                        self.progress_label.config(text="")
                        return success
                
                log_error(
                    Exception("Audio separation failed - output directory not found"),
                    context="extract_audio_stems",
                    extra_info={"demucs_model_dir": demucs_model_dir}
                )
                self.log("ERROR: Audio separation failed - output directory not found", "error")
                # Stop progress indicator on error
                self.progress.stop()
                self.progress.config(mode='indeterminate')
                self.progress_label.config(text="")
                return False
                
            except Exception as e:
                # Restore original sys.argv even if there's an error
                sys.argv = original_argv
                raise e
                
        except Exception as e:
            log_error(e, context="extract_audio_stems", extra_info={
                "input_audio_path": input_audio_path,
                "output_directory": output_directory,
                "base_filename": base_filename
            })
            self.log(f"ERROR [Demucs]: Failed to extract audio stems: {str(e)}", "error")
            # Stop progress indicator on error
            self.progress.stop()
            self.progress.config(mode='indeterminate')
            self.progress_label.config(text="")
            return False
            
    def download_and_convert(self):
        """Main download and conversion process"""
        log_info("=== Starting download and conversion process ===")
        self.log("=== Starting download and conversion process ===")
        
        # Get URL and save directory
        url = self.url_var.get().strip()
        save_dir = self.save_dir_var.get().strip()
        download_mp4 = self.download_mp4_var.get()
        convert_to_mp3 = self.convert_to_mp3_var.get()
        extract_vocals = self.extract_vocals_var.get()
        extract_instrumentals = self.extract_instrumentals_var.get()
        
        self.log(f"URL: {url}")
        self.log(f"Save directory: {save_dir}")
        self.log(f"Download MP4: {download_mp4}")
        self.log(f"Convert to MP3: {convert_to_mp3}")
        self.log(f"Extract vocals: {extract_vocals}")
        self.log(f"Extract instrumentals: {extract_instrumentals}")
        
        log_info(f"Parameters - URL: {url}, Save directory: {save_dir}")
        log_info(f"Format options - MP4: {download_mp4}, MP3: {convert_to_mp3}")
        log_info(f"Extraction options - Vocals: {extract_vocals}, Instrumentals: {extract_instrumentals}")
        
        # Validate inputs
        if not url:
            log_error(
                ValueError("No URL provided"),
                context="download_and_convert"
            )
            self.log("ERROR: No URL provided", "error")
            messagebox.showerror("Error", "Please enter a YouTube URL")
            return
            
        if not save_dir:
            log_error(
                ValueError("No save directory provided"),
                context="download_and_convert"
            )
            self.log("ERROR: No save directory provided", "error")
            messagebox.showerror("Error", "Please select a save directory")
            return
            
        if not os.path.exists(save_dir):
            log_error(
                FileNotFoundError(f"Save directory does not exist: {save_dir}"),
                context="download_and_convert"
            )
            self.log(f"ERROR: Save directory does not exist: {save_dir}", "error")
            messagebox.showerror("Error", "Save directory does not exist")
            return
            
        # Validate YouTube URL
        if not self.is_valid_youtube_url(url):
            log_error(
                ValueError(f"Invalid YouTube URL: {url}"),
                context="download_and_convert"
            )
            self.log(f"ERROR: Invalid YouTube URL: {url}", "error")
            messagebox.showerror("Error", "Please enter a valid YouTube URL")
            return
            
        self.log("All inputs validated successfully")
        log_info("All inputs validated successfully")
            
        # Disable download button and start progress bar
        self.download_button.config(state="disabled")
        self.progress.start()
        self.log("Download button disabled, progress bar started")
        log_info("Download process started")
        
        try:
            downloaded_file = None
            
            # Always download MP4 first at maximum resolution
            self.update_status("Downloading video...")
            self.log("Starting video download process...")
            downloaded_file = self.download_best_video(url, save_dir)
            
            if not downloaded_file:
                log_error(
                    Exception("Download failed"),
                    context="download_and_convert",
                    extra_info={"url": url}
                )
                self.log("ERROR: Download failed", "error")
                return
                
            self.log(f"Downloaded: {os.path.basename(downloaded_file)}")
            self.log(f"Full downloaded file path: {downloaded_file}")
            log_info(f"Downloaded file: {downloaded_file}")
            
            # Get the filename base and extension
            filename_base, file_ext = os.path.splitext(os.path.basename(downloaded_file))
            
            # If we're not converting to MP3 and keeping the MP4, we're done
            if not convert_to_mp3 and download_mp4:
                self.update_status("Download complete!")
                self.log("Download complete!")
                log_info("Download process completed")
                messagebox.showinfo("Success", f"MP4 file saved to:\n{downloaded_file}")
            elif convert_to_mp3:
                # Convert MP4 to MP3
                output_mp3_file = os.path.join(save_dir, f"{filename_base}.mp3")
                
                self.log(f"Filename base: {filename_base}")
                self.log(f"File extension: {file_ext}")
                self.log(f"Output MP3 file path: {output_mp3_file}")
                
                log_info(f"Converting to MP3: {output_mp3_file}")
                
                # Convert MP4 to MP3
                success = self.convert_to_mp3(downloaded_file, output_mp3_file)
                
                if success:
                    self.log(f"SUCCESS: MP3 file saved to: {output_mp3_file}")
                    log_info(f"MP3 conversion completed successfully: {output_mp3_file}")
                    
                    # Split MP3 into vocal and instrumental tracks if requested
                    if extract_vocals or extract_instrumentals:
                        self.update_status("Splitting audio tracks...")
                        self.log("Starting audio track separation...")
                        split_success = self.split_audio_tracks(output_mp3_file, save_dir, filename_base, extract_vocals, extract_instrumentals)
                        
                        if split_success:
                            messages = [f"MP3 file saved to:\n{output_mp3_file}"]
                            if download_mp4:
                                messages.insert(0, f"MP4 file saved to:\n{downloaded_file}")
                            if extract_vocals:
                                messages.append(f"Vocals extracted to:\n{os.path.join(save_dir, f'{filename_base}_vocal.mp3')}")
                            if extract_instrumentals:
                                messages.append(f"Instrumentals extracted to:\n{os.path.join(save_dir, f'{filename_base}_instr.mp3')}")
                            self.update_status("Audio track separation complete!")
                            self.log("Audio track separation complete!")
                            log_info("Audio track separation completed successfully")
                            messagebox.showinfo("Success", "\n\n".join(messages))
                        else:
                            self.log("WARNING: Audio track separation failed", "error")
                            log_error(
                                Exception("Audio track separation failed"),
                                context="download_and_convert"
                            )
                            self.update_status("Conversion complete, track separation failed")
                            if download_mp4:
                                messagebox.showinfo("Partial Success", f"MP4 file saved to:\n{downloaded_file}\n\nMP3 file saved to:\n{output_mp3_file}\n\nAudio track separation failed.")
                            else:
                                messagebox.showinfo("Partial Success", f"MP3 file saved to:\n{output_mp3_file}\n\nAudio track separation failed.")
                    else:
                        self.update_status("Conversion complete!")
                        self.log("Conversion complete!")
                        log_info("Conversion process completed")
                        if download_mp4:
                            messagebox.showinfo("Success", f"MP4 file saved to:\n{downloaded_file}\n\nMP3 file saved to:\n{output_mp3_file}")
                        else:
                            messagebox.showinfo("Success", f"MP3 file saved to:\n{output_mp3_file}")
                else:
                    log_error(
                        Exception("MP3 conversion failed"),
                        context="download_and_convert",
                        extra_info={
                            "downloaded_file": downloaded_file,
                            "output_mp3_file": output_mp3_file
                        }
                    )
                    self.log("ERROR: MP3 conversion failed", "error")
                    self.update_status("Conversion failed")
                    if download_mp4:
                        messagebox.showerror("Error", f"MP4 file saved to:\n{downloaded_file}\n\nConversion to MP3 failed. Check the log for details.")
                    else:
                        messagebox.showerror("Error", "Conversion to MP3 failed. Check the log for details.")
            else:
                # Just keep the MP4 file
                self.update_status("Download complete!")
                self.log("Download complete!")
                log_info("Download process completed")
                messagebox.showinfo("Success", f"MP4 file saved to:\n{downloaded_file}")
                
        except Exception as e:
            log_error(e, context="download_and_convert")
            self.log(f"ERROR: Unexpected error: {str(e)}", "error")
            self.update_status("Error occurred")
            messagebox.showerror("Error", f"An unexpected error occurred:\n{str(e)}")
            # Print full traceback for debugging
            import traceback
            self.log(f"Full traceback: {traceback.format_exc()}", "error")
            
        finally:
            # Re-enable download button and stop progress bar
            self.download_button.config(state="normal")
            self.progress.stop()
            self.progress.config(mode='indeterminate')
            self.progress_label.config(text="")
            self.update_status("Ready")
            self.log("=== Download and conversion process completed ===")
            log_info("=== Download and conversion process completed ===")
            
    def convert_to_wav(self, input_audio_path, output_wav_path, keep_original=False):
        """
        Convert audio file to WAV format with progress tracking
        """
        log_info(f"Starting WAV conversion: {input_audio_path} -> {output_wav_path}")
        if not MOVIEPY_AVAILABLE:
            log_error(
                Exception("MoviePy not available"),
                context="convert_to_wav"
            )
            self.log("ERROR: MoviePy not available", "error")
            return False
            
        if not os.path.exists(input_audio_path):
            log_error(
                FileNotFoundError(f"Input file not found: {input_audio_path}"),
                context="convert_to_wav"
            )
            self.log(f"ERROR: Input file not found: {input_audio_path}", "error")
            return False
            
        try:
            self.update_status("Converting to WAV...")
            self.log(f"Converting to WAV: {os.path.basename(input_audio_path)}")
            self.log(f"Input path: {input_audio_path}")
            self.log(f"Output path: {output_wav_path}")
            
            log_info(f"Loading audio file with MoviePy: {input_audio_path}")
            
            # Switch to determinate progress bar
            self.progress.stop()  # Stop indeterminate mode
            self.progress.config(mode='determinate', maximum=100, value=0)
            
            def progress_callback(progress):
                """Callback function to update progress bar"""
                try:
                    # Update progress bar value
                    percentage = int(progress * 100)
                    self.progress['value'] = percentage
                    self.progress_label.config(text=f"{percentage}%")
                    self.root.update_idletasks()
                except Exception as e:
                    log_error(e, context="progress_callback")
                    self.log(f"Progress callback error: {str(e)}", "error")
            
            self.log("Loading audio file with MoviePy...")
            audio_clip = AudioFileClip(input_audio_path)
            self.log(f"Audio clip loaded. Duration: {getattr(audio_clip, 'duration', 'unknown')} seconds")
            log_info(f"Audio clip loaded. Duration: {getattr(audio_clip, 'duration', 'unknown')} seconds")
            
            # Pass the progress callback to write_audiofile
            self.log("Starting WAV conversion...")
            log_info("Starting WAV conversion process")
            audio_clip.write_audiofile(
                output_wav_path, 
                codec='pcm_s16le',
                logger=None
            )
            audio_clip.close()
            self.log("Audio clip closed.")
            log_info("Audio clip closed")
            
            # Reset progress bar to indeterminate for future operations
            self.progress.config(mode='indeterminate')
            self.progress_label.config(text="")
            
            # Check if output file was created
            if os.path.exists(output_wav_path):
                self.log(f"WAV file created successfully: {output_wav_path}")
                log_info(f"WAV file created successfully: {output_wav_path}")
                
                # Remove intermediate file only if not keeping original for vocal extraction
                if not keep_original:
                    try:
                        os.remove(input_audio_path)
                        self.log("Conversion complete. Intermediate file removed.")
                        log_info("Conversion complete. Intermediate file removed.")
                    except Exception as e:
                        log_error(e, context="convert_to_wav - file removal")
                        self.log(f"Warning: Could not remove intermediate file: {str(e)}", "error")
                else:
                    self.log("Conversion complete. Original file kept for vocal extraction.")
                    log_info("Conversion complete. Original file kept for vocal extraction.")
                
                return True
            else:
                log_error(
                    Exception(f"WAV file was not created at {output_wav_path}"),
                    context="convert_to_wav"
                )
                self.log(f"ERROR: WAV file was not created at {output_wav_path}", "error")
                # Reset progress bar to indeterminate on error
                self.progress.config(mode='indeterminate')
                self.progress_label.config(text="")
                return False
                
        except Exception as e:
            log_error(e, context="convert_to_wav", extra_info={
                "input_audio_path": input_audio_path,
                "output_wav_path": output_wav_path
            })
            self.log(f"ERROR [MoviePy]: Failed to convert to WAV: {str(e)}", "error")
            # Reset progress bar to indeterminate on error
            self.progress.config(mode='indeterminate')
            self.progress_label.config(text="")
            # Print full traceback for debugging
            import traceback
            self.log(f"Full traceback: {traceback.format_exc()}", "error")
            return False
            
    def convert_to_mp3(self, input_video_path, output_mp3_path):
        """
        Convert video file to MP3 format with progress tracking
        """
        log_info(f"Starting MP3 conversion: {input_video_path} -> {output_mp3_path}")
        if not MOVIEPY_AVAILABLE:
            log_error(
                Exception("MoviePy not available"),
                context="convert_to_mp3"
            )
            self.log("ERROR: MoviePy not available", "error")
            return False
            
        if not os.path.exists(input_video_path):
            log_error(
                FileNotFoundError(f"Input file not found: {input_video_path}"),
                context="convert_to_mp3"
            )
            self.log(f"ERROR: Input file not found: {input_video_path}", "error")
            return False
            
        try:
            self.update_status("Converting to MP3...")
            self.log(f"Converting to MP3: {os.path.basename(input_video_path)}")
            self.log(f"Input path: {input_video_path}")
            self.log(f"Output path: {output_mp3_path}")
            
            log_info(f"Loading video file with MoviePy: {input_video_path}")
            
            # Switch to determinate progress bar
            self.progress.stop()  # Stop indeterminate mode
            self.progress.config(mode='determinate', maximum=100, value=0)
            
            def progress_callback(progress):
                """Callback function to update progress bar"""
                try:
                    # Update progress bar value
                    percentage = int(progress * 100)
                    self.progress['value'] = percentage
                    self.progress_label.config(text=f"{percentage}%")
                    self.root.update_idletasks()
                except Exception as e:
                    log_error(e, context="progress_callback")
                    self.log(f"Progress callback error: {str(e)}", "error")
            
            self.log("Loading video file with MoviePy...")
            try:
                # Try the new MoviePy 2.x import first
                from moviepy.editor import VideoFileClip
            except ImportError:
                # Fall back to the older import for compatibility
                from moviepy import VideoFileClip
            video_clip = VideoFileClip(input_video_path)
            audio_clip = video_clip.audio
            self.log(f"Video clip loaded. Duration: {getattr(video_clip, 'duration', 'unknown')} seconds")
            log_info(f"Video clip loaded. Duration: {getattr(video_clip, 'duration', 'unknown')} seconds")
            
            # Pass the progress callback to write_audiofile
            self.log("Starting MP3 conversion...")
            log_info("Starting MP3 conversion process")
            audio_clip.write_audiofile(
                output_mp3_path, 
                codec='mp3',
                logger=None
            )
            audio_clip.close()
            video_clip.close()
            self.log("Audio clip closed.")
            log_info("Audio clip closed")
            
            # Reset progress bar to indeterminate for future operations
            self.progress.config(mode='indeterminate')
            self.progress_label.config(text="")
            
            # Check if output file was created
            if os.path.exists(output_mp3_path):
                self.log(f"MP3 file created successfully: {output_mp3_path}")
                log_info(f"MP3 file created successfully: {output_mp3_path}")
                
                return True
            else:
                log_error(
                    Exception(f"MP3 file was not created at {output_mp3_path}"),
                    context="convert_to_mp3"
                )
                self.log(f"ERROR: MP3 file was not created at {output_mp3_path}", "error")
                # Reset progress bar to indeterminate on error
                self.progress.config(mode='indeterminate')
                self.progress_label.config(text="")
                return False
                
        except Exception as e:
            log_error(e, context="convert_to_mp3", extra_info={
                "input_video_path": input_video_path,
                "output_mp3_path": output_mp3_path
            })
            self.log(f"ERROR [MoviePy]: Failed to convert to MP3: {str(e)}", "error")
            # Reset progress bar to indeterminate on error
            self.progress.config(mode='indeterminate')
            self.progress_label.config(text="")
            # Print full traceback for debugging
            import traceback
            self.log(f"Full traceback: {traceback.format_exc()}", "error")
            return False

    def split_audio_tracks(self, input_mp3_path, output_directory, base_filename, extract_vocals, extract_instrumentals):
        """
        Split MP3 file into vocal and instrumental tracks using Demucs
        """
        log_info(f"Starting audio track separation for: {input_mp3_path}")
        if not DEMUCS_AVAILABLE:
            log_error(
                Exception("Demucs not available for audio separation"),
                context="split_audio_tracks"
            )
            self.log("ERROR: Demucs not available for audio separation", "error")
            return False
            
        try:
            self.update_status("Splitting audio tracks...")
            self.log("Splitting audio tracks using Demucs...")
            
            # Show processing message
            self.progress.config(mode='indeterminate')
            self.progress.start()
            self.progress_label.config(text="Processing...")
            
            # Import demucs modules
            from demucs.separate import main as demucs_main
            
            # Create output directory for demucs
            demucs_output_dir = os.path.join(output_directory, "demucs_output")
            os.makedirs(demucs_output_dir, exist_ok=True)
            
            # Save original sys.argv
            import sys
            original_argv = sys.argv.copy()
            
            try:
                # Set up demucs arguments
                sys.argv = [
                    'demucs',
                    '--two-stems', 'vocals',
                    '-o', demucs_output_dir,
                    input_mp3_path
                ]
                
                # Run demucs separation
                demucs_main()
                
                # Restore original sys.argv
                sys.argv = original_argv
                
                # Look for the separated files in the output directory
                # Demucs creates a structure like: demucs_output/htdemucs/filename/vocals.wav and no_vocals.wav
                demucs_model_dir = os.path.join(demucs_output_dir, "htdemucs")
                
                if os.path.exists(demucs_model_dir):
                    # Get the subdirectory name (usually the filename without extension)
                    subdirs = [d for d in os.listdir(demucs_model_dir) if os.path.isdir(os.path.join(demucs_model_dir, d))]
                    
                    if subdirs:
                        success = True
                        
                        # Extract vocals if requested
                        if extract_vocals:
                            vocals_file = os.path.join(demucs_model_dir, subdirs[0], "vocals.wav")
                            output_vocals_file = os.path.join(output_directory, f"{base_filename}_vocal.mp3")
                            
                            if os.path.exists(vocals_file):
                                # Convert WAV to MP3
                                try:
                                    # Try the new MoviePy 2.x import first
                                    from moviepy.editor import AudioFileClip
                                except ImportError:
                                    # Fall back to the older import for compatibility
                                    from moviepy import AudioFileClip
                                audio_clip = AudioFileClip(vocals_file)
                                audio_clip.write_audiofile(output_vocals_file, codec='mp3', logger=None)
                                audio_clip.close()
                                
                                self.log(f"Vocals extracted successfully: {output_vocals_file}")
                                log_info(f"Vocals extracted successfully: {output_vocals_file}")
                            else:
                                self.log("ERROR: Vocals file not found", "error")
                                log_error(
                                    FileNotFoundError("Vocals file not found"),
                                    context="split_audio_tracks",
                                    extra_info={"expected_path": vocals_file}
                                )
                                success = False
                        
                        # Extract instrumentals if requested
                        if extract_instrumentals:
                            instr_file = os.path.join(demucs_model_dir, subdirs[0], "no_vocals.wav")
                            output_instr_file = os.path.join(output_directory, f"{base_filename}_instr.mp3")
                            
                            if os.path.exists(instr_file):
                                # Convert WAV to MP3
                                try:
                                    # Try the new MoviePy 2.x import first
                                    from moviepy.editor import AudioFileClip
                                except ImportError:
                                    # Fall back to the older import for compatibility
                                    from moviepy import AudioFileClip
                                audio_clip = AudioFileClip(instr_file)
                                audio_clip.write_audiofile(output_instr_file, codec='mp3', logger=None)
                                audio_clip.close()
                                
                                self.log(f"Instrumentals extracted successfully: {output_instr_file}")
                                log_info(f"Instrumentals extracted successfully: {output_instr_file}")
                            else:
                                self.log("ERROR: Instrumentals file not found", "error")
                                log_error(
                                    FileNotFoundError("Instrumentals file not found"),
                                    context="split_audio_tracks",
                                    extra_info={"expected_path": instr_file}
                                )
                                success = False
                            
                        # Stop progress indicator when done
                        self.progress.stop()
                        self.progress.config(mode='indeterminate')
                        self.progress_label.config(text="")
                        return success
                
                log_error(
                    Exception("Audio separation failed - output directory not found"),
                    context="split_audio_tracks",
                    extra_info={"demucs_model_dir": demucs_model_dir}
                )
                self.log("ERROR: Audio separation failed - output directory not found", "error")
                # Stop progress indicator on error
                self.progress.stop()
                self.progress.config(mode='indeterminate')
                self.progress_label.config(text="")
                return False
                
            except Exception as e:
                # Restore original sys.argv even if there's an error
                sys.argv = original_argv
                raise e
                
        except Exception as e:
            log_error(e, context="split_audio_tracks", extra_info={
                "input_mp3_path": input_mp3_path,
                "output_directory": output_directory,
                "base_filename": base_filename
            })
            self.log(f"ERROR [Demucs]: Failed to split audio tracks: {str(e)}", "error")
            # Stop progress indicator on error
            self.progress.stop()
            self.progress.config(mode='indeterminate')
            self.progress_label.config(text="")
            return False

    def is_valid_youtube_url(self, url):
        """Check if URL is a valid YouTube URL"""
        log_info(f"Validating YouTube URL: {url}")
        import re
        youtube_regex = (
            r'(https?://)?(www\.)?'
            r'(youtube|youtu|youtube-nocookie)\.(com|be)/'
            r'(watch\?v=|embed/|v/|.+\\?v=)?([^&=%\?]{11})')
        match = re.search(youtube_regex, url)
        is_valid = bool(match)
        log_info(f"URL validation result: {is_valid}")
        return is_valid
        
    def start_download(self):
        """Start download in a separate thread to prevent UI freezing"""
        log_info("Starting download in separate thread")
        thread = threading.Thread(target=self.download_and_convert)
        thread.daemon = True
        thread.start()

def main():
    log_info("Starting YouTube to WAV Converter GUI application")
    root = tk.Tk()
    app = YouTubeToWavApp(root)
    log_info("GUI application initialized successfully")
    root.mainloop()
    log_info("GUI application closed")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log_error(e, context="__main__")
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()