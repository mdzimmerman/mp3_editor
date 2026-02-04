# MP3 Metadata Editor - Command Line Tool

A Python command-line tool for editing MP3 metadata (ID3 tags) and renaming files in bulk.

## Installation

```bash
pip install -r requirements.txt
```

Or install packages individually:
```bash
pip install mutagen click
```

## Usage

The tool has three main commands: `export`, `import`, and `rename`.

### 1. Export Metadata to CSV

Export all MP3 metadata from a directory to a CSV file:

```bash
python mp3_editor.py export /path/to/music
```

This creates `mp3_metadata.csv` in the music directory with all current metadata.

**Specify a custom output file:**
```bash
python mp3_editor.py export /path/to/music -o my_songs.csv
```

**CSV Format:**
```csv
filename,title,artist,album,albumartist,date,genre,tracknumber,discnumber,new_filename
song1.mp3,First Song,Artist Name,Album Title,Artist Name,2024,Rock,1,1,01 - First Song.mp3
```

### 2. Import Metadata from CSV

After editing the CSV file, import the changes back to your MP3 files:

```bash
python mp3_editor.py import-csv /path/to/music mp3_metadata.csv
```

This will update metadata AND rename files (if `new_filename` column is filled).

**Preview changes first (dry run):**
```bash
python mp3_editor.py import-csv /path/to/music mp3_metadata.csv --dry-run
```

This shows what will change without applying any modifications.

### 3. Rename Files Based on Metadata Pattern

Rename all MP3 files using their metadata:

```bash
python mp3_editor.py rename /path/to/music "{tracknumber} - {artist} - {title}"
```

This will rename all files based on the pattern.

**Preview changes first (dry run):**
```bash
python mp3_editor.py rename /path/to/music "{tracknumber} - {artist} - {title}" --dry-run
```

This shows what will be renamed without making any changes.

**Available metadata fields for patterns:**
- `{artist}` - Artist name
- `{title}` - Song title
- `{album}` - Album name
- `{albumartist}` - Album artist
- `{tracknumber}` - Track number
- `{date}` - Release date/year
- `{genre}` - Genre

**Example patterns:**
```bash
# Track number and title
python mp3_editor.py rename /path/to/music "{tracknumber} - {title}"

# Artist and song title
python mp3_editor.py rename /path/to/music "{artist} - {title}"

# Track, artist, and title
python mp3_editor.py rename /path/to/music "{tracknumber} - {artist} - {title}"

# Album and track number
python mp3_editor.py rename /path/to/music "{album} - {tracknumber}"
```

## Typical Workflow

### Workflow 1: Edit metadata in Excel/spreadsheet

1. **Export current metadata:**
   ```bash
   python mp3_editor.py export ~/Music/MyAlbum
   ```

2. **Edit the CSV file** in Excel, LibreOffice, or any spreadsheet program
   - Update titles, artists, albums, etc.
   - Optionally fill in the `new_filename` column to rename files

3. **Preview changes (recommended):**
   ```bash
   python mp3_editor.py import-csv ~/Music/MyAlbum mp3_metadata.csv --dry-run
   ```

4. **Apply changes:**
   ```bash
   python mp3_editor.py import-csv ~/Music/MyAlbum mp3_metadata.csv
   ```

### Workflow 2: Quick rename from existing metadata

If your MP3s already have correct metadata but messy filenames:

1. **Preview the rename:**
   ```bash
   python mp3_editor.py rename ~/Music/MyAlbum "{tracknumber} - {title}" --dry-run
   ```

2. **Apply the rename:**
   ```bash
   python mp3_editor.py rename ~/Music/MyAlbum "{tracknumber} - {title}"
   ```

## Windows Usage

On Windows, you can use the same commands:

```cmd
python mp3_editor.py export "C:\Users\YourName\Music\MyAlbum"
python mp3_editor.py import-csv "C:\Users\YourName\Music\MyAlbum" mp3_metadata.csv
python mp3_editor.py rename "C:\Users\YourName\Music\MyAlbum" "{artist} - {title}"
```

## Advanced Options

### Get help for any command:
```bash
python mp3_editor.py --help
python mp3_editor.py export --help
python mp3_editor.py import-csv --help
python mp3_editor.py rename --help
```

### Dry run mode
Use the `--dry-run` flag to preview changes without applying them:
```bash
python mp3_editor.py import-csv /path/to/music metadata.csv --dry-run
python mp3_editor.py rename /path/to/music "{title}" --dry-run
```

This is recommended before making bulk changes to verify the results.

## Safety Features

- **Dry run mode** - Preview changes before applying with `--dry-run` flag
- **Duplicate file detection** - Won't rename if target filename already exists
- **Invalid character handling** - Automatically removes/replaces invalid filename characters
- **Error handling** - Continues processing other files if one fails

## Troubleshooting

**"mutagen library not found" or "click library not found"**
```bash
pip install -r requirements.txt
```

**"No MP3 files found"**
- Check that the directory path is correct
- Ensure files have `.mp3` extension (case-sensitive on some systems)

**"File not found" during import**
- Make sure the `filename` column in CSV matches actual filenames
- Check that you're pointing to the correct directory

**Files won't rename**
- Check if target filename already exists
- Ensure you have write permissions in the directory

## CSV Column Reference

| Column | Required | Description |
|--------|----------|-------------|
| `filename` | Yes | Original MP3 filename (must match actual file) |
| `title` | No | Song title |
| `artist` | No | Artist name |
| `album` | No | Album name |
| `albumartist` | No | Album artist (for compilations) |
| `date` | No | Release year/date |
| `genre` | No | Music genre |
| `tracknumber` | No | Track number |
| `discnumber` | No | Disc number (for multi-disc albums) |
| `new_filename` | No | New filename (leave empty to keep current name) |

**Note:** Empty cells in the CSV will not update that field - existing metadata is preserved.

## License

This tool is provided as-is for personal use.
