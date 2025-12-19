"""
Sound File Training Dataset Builder
A GUI application for categorizing sound files into playlists
"""
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import random
from pathlib import Path
import pygame
from typing import List, Optional


class SoundCategorizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Sound File Training Dataset Builder")
        self.root.geometry("600x400")

        # Initialize pygame mixer for audio playback
        pygame.mixer.init()

        # Application state
        self.sound_files: List[Path] = []
        self.remaining_files: List[Path] = []
        self.current_file: Optional[Path] = None
        self.playlists = {}  # {playlist_name: [file_paths]}
        self.categorization_history = []  # Stack for undo functionality
        self.folder_path: Optional[Path] = None
        self.export_folder: Optional[Path] = None

        # Supported audio formats
        self.audio_extensions = {'.mp3', '.wav', '.ogg', '.flac', '.aac', '.m4a', '.wma'}

        # Playback state
        self.is_playing = False
        self.audio_length = 0  # Duration in seconds
        self.seeking = False  # Flag to prevent updates while user is dragging slider
        self.start_position = 0  # Track where playback started from (for seeking)

        self.setup_ui()

    def setup_ui(self):
        """Create the GUI layout"""
        # Title
        title_label = tk.Label(
            self.root,
            text="Sound File Training Dataset Builder",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=10)

        # Folder selection section
        folder_frame = tk.Frame(self.root)
        folder_frame.pack(pady=10)

        self.folder_label = tk.Label(folder_frame, text="No folder selected", fg="gray")
        self.folder_label.pack(side=tk.LEFT, padx=5)

        select_folder_btn = tk.Button(
            folder_frame,
            text="Select Folder",
            command=self.select_folder,
            bg="#4CAF50",
            fg="white",
            padx=10
        )
        select_folder_btn.pack(side=tk.LEFT)

        # Export folder selection section
        export_frame = tk.Frame(self.root)
        export_frame.pack(pady=5)

        self.export_label = tk.Label(export_frame, text="Export: Same as source", fg="gray")
        self.export_label.pack(side=tk.LEFT, padx=5)

        select_export_btn = tk.Button(
            export_frame,
            text="Set Export Folder",
            command=self.select_export_folder,
            bg="#2196F3",
            fg="white",
            padx=10
        )
        select_export_btn.pack(side=tk.LEFT)

        # Current file display
        self.file_label = tk.Label(
            self.root,
            text="No file loaded",
            font=("Arial", 10),
            wraplength=550,
            fg="blue"
        )
        self.file_label.pack(pady=10)

        # Playback controls
        playback_frame = tk.Frame(self.root)
        playback_frame.pack(pady=10)

        self.play_btn = tk.Button(
            playback_frame,
            text="▶ Play",
            command=self.play_sound,
            state=tk.DISABLED,
            width=10
        )
        self.play_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = tk.Button(
            playback_frame,
            text="⏹ Stop",
            command=self.stop_sound,
            state=tk.DISABLED,
            width=10
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.skip_btn = tk.Button(
            playback_frame,
            text="⏭ Skip",
            command=self.skip_file,
            state=tk.DISABLED,
            width=10,
            bg="#FFC107",
            fg="black"
        )
        self.skip_btn.pack(side=tk.LEFT, padx=5)

        # Time slider section
        slider_frame = tk.Frame(self.root)
        slider_frame.pack(pady=5, padx=20, fill=tk.X)

        self.time_current_label = tk.Label(slider_frame, text="0:00", width=5)
        self.time_current_label.pack(side=tk.LEFT, padx=5)

        self.time_slider = tk.Scale(
            slider_frame,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            showvalue=False,
            command=self.on_slider_change,
            state=tk.DISABLED
        )
        self.time_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        # Bind mouse events for seeking
        self.time_slider.bind("<ButtonPress-1>", self.on_slider_press)
        self.time_slider.bind("<ButtonRelease-1>", self.on_slider_release)
        self.time_slider.bind("<B1-Motion>", self.on_slider_drag)

        self.time_total_label = tk.Label(slider_frame, text="0:00", width=5)
        self.time_total_label.pack(side=tk.LEFT, padx=5)

        # Categorization buttons
        category_frame = tk.Frame(self.root)
        category_frame.pack(pady=20)

        self.category_btn1 = tk.Button(
            category_frame,
            text="Category 1",
            command=lambda: self.categorize_file(0),
            state=tk.DISABLED,
            width=20,
            height=2,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10, "bold")
        )
        self.category_btn1.pack(side=tk.LEFT, padx=10)

        self.category_btn2 = tk.Button(
            category_frame,
            text="Category 2",
            command=lambda: self.categorize_file(1),
            state=tk.DISABLED,
            width=20,
            height=2,
            bg="#FF9800",
            fg="white",
            font=("Arial", 10, "bold")
        )
        self.category_btn2.pack(side=tk.LEFT, padx=10)

        # Rename category buttons
        rename_frame = tk.Frame(self.root)
        rename_frame.pack(pady=5)

        rename_btn1 = tk.Button(
            rename_frame,
            text="Rename Category 1",
            command=lambda: self.rename_category(0),
            width=20
        )
        rename_btn1.pack(side=tk.LEFT, padx=10)

        rename_btn2 = tk.Button(
            rename_frame,
            text="Rename Category 2",
            command=lambda: self.rename_category(1),
            width=20
        )
        rename_btn2.pack(side=tk.LEFT, padx=10)

        # Undo and Exit buttons
        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=20)

        self.undo_btn = tk.Button(
            control_frame,
            text="↶ Undo",
            command=self.undo_categorization,
            state=tk.DISABLED,
            width=15
        )
        self.undo_btn.pack(side=tk.LEFT, padx=10)

        exit_btn = tk.Button(
            control_frame,
            text="Exit",
            command=self.exit_app,
            width=15,
            bg="#f44336",
            fg="white"
        )
        exit_btn.pack(side=tk.LEFT, padx=10)

        # Status bar
        self.status_label = tk.Label(
            self.root,
            text="Select a folder to begin",
            font=("Arial", 9),
            fg="gray"
        )
        self.status_label.pack(side=tk.BOTTOM, pady=5)

    def select_folder(self):
        """Prompt user to select a folder containing sound files"""
        folder = filedialog.askdirectory(title="Select Folder with Sound Files")
        if folder:
            self.folder_path = Path(folder)
            self.folder_label.config(text=f"...{str(self.folder_path)[-40:]}")
            # Set export folder to same as source by default
            if not self.export_folder:
                self.export_folder = self.folder_path
                self.export_label.config(text="Export: Same as source")
            self.scan_folder()

    def select_export_folder(self):
        """Prompt user to select an export folder for .m3u files"""
        folder = filedialog.askdirectory(title="Select Export Folder for Playlists")
        if folder:
            self.export_folder = Path(folder)
            self.export_label.config(text=f"Export: ...{str(self.export_folder)[-30:]}")
            # Re-save all existing playlists to new location
            for playlist_name in self.playlists:
                self.save_playlist(playlist_name)

    def scan_folder(self):
        """Scan the selected folder and subfolders for sound files"""
        if not self.folder_path:
            return

        self.sound_files = []
        for ext in self.audio_extensions:
            self.sound_files.extend(self.folder_path.rglob(f"*{ext}"))

        if not self.sound_files:
            messagebox.showwarning(
                "No Sound Files",
                "No supported audio files found in the selected folder."
            )
            self.status_label.config(text="No sound files found")
            return

        self.remaining_files = self.sound_files.copy()
        random.shuffle(self.remaining_files)

        self.status_label.config(
            text=f"Found {len(self.sound_files)} sound files"
        )

        # Enable buttons
        self.category_btn1.config(state=tk.NORMAL)
        self.category_btn2.config(state=tk.NORMAL)

        # Load first file
        self.load_next_file()

    def load_next_file(self):
        """Load and display the next random sound file"""
        if not self.remaining_files:
            messagebox.showinfo(
                "Complete",
                "All files have been categorized!"
            )
            self.status_label.config(text="All files categorized")
            self.current_file = None
            self.file_label.config(text="All files categorized")
            self.play_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.DISABLED)
            self.skip_btn.config(state=tk.DISABLED)
            return

        self.current_file = self.remaining_files[0]
        self.file_label.config(text=f"Current: {self.current_file.name}")

        remaining_count = len(self.remaining_files)
        total_count = len(self.sound_files)
        self.status_label.config(
            text=f"Remaining: {remaining_count}/{total_count}"
        )

        # Enable play button
        self.play_btn.config(state=tk.NORMAL)
        self.skip_btn.config(state=tk.NORMAL)

        # Auto-play the file
        self.play_sound()

    def play_sound(self):
        """Play the current sound file"""
        if not self.current_file:
            return

        try:
            pygame.mixer.music.load(str(self.current_file))
            pygame.mixer.music.play()
            self.is_playing = True
            self.stop_btn.config(state=tk.NORMAL)
            self.start_position = 0  # Reset start position

            # Get audio length using pygame.mixer.Sound for better duration detection
            try:
                sound = pygame.mixer.Sound(str(self.current_file))
                self.audio_length = sound.get_length()
                self.time_slider.config(to=int(self.audio_length), state=tk.NORMAL)
                self.time_total_label.config(text=self.format_time(self.audio_length))
            except:
                # Fallback if Sound fails (for some formats)
                self.audio_length = 0
                self.time_slider.config(state=tk.DISABLED)

            # Start updating position
            self.update_playback_position()

        except Exception as e:
            messagebox.showerror("Playback Error", f"Could not play file:\n{str(e)}")

    def stop_sound(self):
        """Stop playing the current sound"""
        pygame.mixer.music.stop()
        self.is_playing = False
        self.time_slider.set(0)
        self.time_current_label.config(text="0:00")

    def skip_file(self):
        """Skip the current file without categorizing it - moves it to the end of the queue"""
        if not self.current_file:
            return

        # Stop current playback
        self.stop_sound()

        # Move current file to the end of the remaining files
        current = self.remaining_files.pop(0)
        self.remaining_files.append(current)

        # Update status
        remaining_count = len(self.remaining_files)
        total_count = len(self.sound_files)
        self.status_label.config(
            text=f"Remaining: {remaining_count}/{total_count} (Skipped)"
        )

        # Load next file
        self.load_next_file()

    def categorize_file(self, category_index):
        """Add current file to the specified category playlist"""
        if not self.current_file:
            return

        # Get category name
        if category_index == 0:
            category_name = self.category_btn1.cget("text")
        else:
            category_name = self.category_btn2.cget("text")

        # Initialize playlist if needed
        if category_name not in self.playlists:
            self.playlists[category_name] = []

        # Add file to playlist
        self.playlists[category_name].append(self.current_file)

        # Save to history for undo
        self.categorization_history.append({
            'file': self.current_file,
            'category': category_name
        })

        # Enable undo button
        self.undo_btn.config(state=tk.NORMAL)

        # Save playlist to .m3u file
        self.save_playlist(category_name)

        # Remove from remaining files
        self.remaining_files.pop(0)

        # Stop current playback
        self.stop_sound()

        # Load next file
        self.load_next_file()

    def save_playlist(self, playlist_name):
        """Save playlist to .m3u file"""
        if not self.export_folder:
            # Default to folder_path if export_folder not set
            self.export_folder = self.folder_path

        if not self.export_folder:
            return

        # Create export folder if it doesn't exist
        try:
            self.export_folder.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Folder Error", f"Could not create export folder:\n{str(e)}")
            return

        # Create safe filename from playlist name
        safe_name = "".join(c for c in playlist_name if c.isalnum() or c in (' ', '-', '_')).strip()
        playlist_file = self.export_folder / f"{safe_name}.m3u"

        try:
            with open(playlist_file, 'w', encoding='utf-8') as f:
                f.write("#EXTM3U\n")
                for sound_file in self.playlists[playlist_name]:
                    # Write relative path if possible (relative to export folder), otherwise absolute
                    f.write(f"{sound_file}\n")
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save playlist:\n{str(e)}")

    def rename_category(self, category_index):
        """Rename a category button"""
        button = self.category_btn1 if category_index == 0 else self.category_btn2
        current_name = button.cget("text")

        new_name = simpledialog.askstring(
            "Rename Category",
            f"Enter new name for '{current_name}':",
            initialvalue=current_name
        )

        if new_name and new_name.strip():
            # Update playlists dictionary
            if current_name in self.playlists:
                self.playlists[new_name] = self.playlists.pop(current_name)
                # Re-save with new name
                self.save_playlist(new_name)

            # Update history
            for entry in self.categorization_history:
                if entry['category'] == current_name:
                    entry['category'] = new_name

            # Update button text
            button.config(text=new_name)

    def undo_categorization(self):
        """Undo the last file categorization"""
        if not self.categorization_history:
            return

        # Get last categorization
        last_action = self.categorization_history.pop()
        file_path = last_action['file']
        category = last_action['category']

        # Remove from playlist
        if category in self.playlists and file_path in self.playlists[category]:
            self.playlists[category].remove(file_path)
            self.save_playlist(category)

        # Add back to remaining files at the beginning
        self.remaining_files.insert(0, file_path)

        # Stop current playback
        self.stop_sound()

        # Load the undone file
        self.current_file = file_path
        self.file_label.config(text=f"Current: {self.current_file.name}")

        remaining_count = len(self.remaining_files)
        total_count = len(self.sound_files)
        self.status_label.config(
            text=f"Remaining: {remaining_count}/{total_count} (Undone)"
        )

        # Auto-play
        self.play_sound()

        # Disable undo if no more history
        if not self.categorization_history:
            self.undo_btn.config(state=tk.DISABLED)

    def format_time(self, seconds):
        """Format seconds into MM:SS string"""
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins}:{secs:02d}"

    def update_playback_position(self):
        """Update the slider position based on current playback time"""
        if self.is_playing and pygame.mixer.music.get_busy() and not self.seeking:
            # Get current position (in milliseconds) and add start offset
            pos = (pygame.mixer.music.get_pos() / 1000.0) + self.start_position

            # Update slider and time label
            if self.audio_length > 0:
                self.time_slider.set(int(pos))
                self.time_current_label.config(text=self.format_time(pos))

            # Schedule next update
            self.root.after(100, self.update_playback_position)
        elif not pygame.mixer.music.get_busy() and self.is_playing:
            # Playback finished
            self.is_playing = False
            self.time_slider.set(0)
            self.time_current_label.config(text="0:00")

    def on_slider_press(self, event):
        """Handle mouse press on slider - pause position updates"""
        self.seeking = True

    def on_slider_drag(self, event):
        """Handle dragging on slider - update time display"""
        if self.seeking and self.audio_length > 0:
            # Get the current slider value
            current_val = self.time_slider.get()
            self.time_current_label.config(text=self.format_time(float(current_val)))

    def on_slider_release(self, event):
        """Handle mouse release on slider - seek to new position"""
        if self.audio_length > 0:
            # Small delay to ensure slider value is updated
            self.root.after(10, self._perform_seek)
        else:
            self.seeking = False

    def _perform_seek(self):
        """Actually perform the seek operation"""
        new_pos = self.time_slider.get()
        self.start_position = new_pos  # Remember where we're starting from

        # Pygame doesn't support seeking directly with music.play()
        # We need to reload and start from position
        try:
            pygame.mixer.music.load(str(self.current_file))
            pygame.mixer.music.play(start=new_pos)
            self.is_playing = True
        except:
            pass  # Some formats don't support seeking
        self.seeking = False
        self.update_playback_position()

    def on_slider_change(self, value):
        """Handle slider value change"""
        if not self.seeking and self.audio_length > 0:
            # Only update display when not seeking (during playback updates)
            self.time_current_label.config(text=self.format_time(float(value)))

    def exit_app(self):
        """Exit the application"""
        # Stop any playing sound
        pygame.mixer.music.stop()
        pygame.mixer.quit()

        # Confirm exit if there are uncategorized files
        if self.remaining_files:
            if messagebox.askyesno(
                "Confirm Exit",
                f"There are {len(self.remaining_files)} uncategorized files.\nAre you sure you want to exit?"
            ):
                self.root.destroy()
        else:
            self.root.destroy()


def main():
    root = tk.Tk()
    app = SoundCategorizer(root)
    root.mainloop()


if __name__ == "__main__":
    main()

