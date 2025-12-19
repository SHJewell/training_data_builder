# Sound File Training Dataset Builder

A GUI application for categorizing sound files into playlists to build training datasets.

## Features

- **Folder Scanning**: Recursively scans a selected folder and all subfolders for sound files
- **Audio Playback**: Automatically plays each sound file for easy categorization
- **Two Customizable Categories**: Two category buttons that can be renamed to suit your needs
- **M3U Playlist Export**: Automatically saves categorized files to .m3u playlist files
- **Undo Functionality**: Undo the last categorization if you make a mistake
- **Progress Tracking**: Shows remaining files and total count
- **Random Selection**: Plays files in random order to avoid bias

## Supported Audio Formats

- MP3 (.mp3)
- WAV (.wav)
- OGG (.ogg)
- FLAC (.flac)
- AAC (.aac)
- M4A (.m4a)
- WMA (.wma)

## Installation

1. Ensure you have Python 3.7+ installed
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python main.py
```

2. Click **"Select Folder"** to choose a folder containing your sound files

3. (Optional) Click **"Set Export Folder"** to choose where .m3u playlist files will be saved
   - If not set, playlists are saved in the same folder as the sound files
   - You can change the export folder at any time
   - Existing playlists will be moved to the new location when changed

4. The application will scan the folder and all subfolders for audio files

5. Each sound file will automatically play when loaded

6. Use the **Play** and **Stop** buttons to control playback

7. Use the **time slider** to:
   - See the current playback position and total duration
   - Click or drag to jump to any part of the audio file
   - Preview different sections of the sound before categorizing

8. Click **"Rename Category 1"** or **"Rename Category 2"** to customize the category names (e.g., "Speech", "Music", "Noise", etc.)

9. Click one of the two category buttons to add the current file to that category's playlist
   - The .m3u file is immediately created/updated after each categorization

10. After categorization, the next random file will automatically load and play

11. Use the **"Undo"** button to reverse the last categorization
    - The .m3u file will be updated to remove the undone file

12. Click **"Exit"** when done (you'll be warned if there are uncategorized files)

## Output

The application creates .m3u playlist files in the export folder (or the source folder if no export folder is set):
- `{Category1Name}.m3u` - Contains all files categorized under Category 1
- `{Category2Name}.m3u` - Contains all files categorized under Category 2

These playlist files are:
- **Created immediately** when you categorize the first file to a category
- **Updated automatically** after each categorization
- **Updated when you undo** a categorization
- Using relative paths when possible, making them portable within the folder structure

## Controls

- **Select Folder**: Choose the root folder containing sound files
- **Set Export Folder**: Choose where to save .m3u playlist files (optional - defaults to source folder)
- **Play**: Play the current sound file
- **Stop**: Stop playback
- **Time Slider**: Scrub through the audio file - shows current position and total duration, drag to jump to any part
- **Category Buttons**: Add current file to the selected category (saves .m3u immediately)
- **Rename Category**: Change the name of a category button
- **Undo**: Reverse the last categorization (updates .m3u file)
- **Exit**: Close the application

## Tips

- The application shuffles files randomly to help avoid sequential bias in your dataset
- You can rename categories at any time to match your classification needs
- Playlist files are automatically updated after each categorization
- The application will alert you when all files have been categorized
- Use the time slider to preview different parts of long audio files before categorizing
- The time slider shows the format MM:SS for both current position and total duration

