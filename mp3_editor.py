#!/usr/bin/env python3
"""
MP3 File Editor - Command Line Tool
Edit MP3 metadata (ID3 tags) and rename files via command line.
Can export/import metadata using CSV files.
"""

import os
import sys
import csv
import click
from pathlib import Path

try:
    from mutagen.easyid3 import EasyID3
    from mutagen.id3 import ID3, ID3NoHeaderError
    from mutagen.mp3 import MP3
except ImportError:
    click.echo("Error: mutagen library not found.", err=True)
    click.echo("Install it with: pip install mutagen", err=True)
    sys.exit(1)


def list_mp3_files(directory):
    """List all MP3 files in the given directory."""
    path = Path(directory)
    return list(path.glob("*.mp3"))


def display_metadata(filepath):
    """Display current metadata for an MP3 file."""
    try:
        audio = EasyID3(filepath)
        click.echo(f"\nCurrent metadata for: {filepath.name}")
        click.echo("-" * 50)
        for key, value in audio.items():
            click.echo(f"{key}: {value[0] if value else 'N/A'}")
        
        # Display bitrate and length
        mp3_info = MP3(filepath)
        click.echo(f"Bitrate: {mp3_info.info.bitrate // 1000} kbps")
        click.echo(f"Length: {int(mp3_info.info.length // 60)}:{int(mp3_info.info.length % 60):02d}")
        click.echo("-" * 50)
        return audio
    except ID3NoHeaderError:
        click.echo(f"No ID3 tag found in {filepath.name}. Creating new tag.")
        audio = EasyID3()
        audio.save(filepath)
        return audio
    except Exception as e:
        click.echo(f"Error reading {filepath}: {e}", err=True)
        return None


def edit_metadata(filepath, updates):
    """
    Edit metadata for an MP3 file.
    
    Args:
        filepath: Path to the MP3 file
        updates: Dictionary of tag:value pairs to update
    """
    try:
        audio = EasyID3(filepath)
        
        for tag, value in updates.items():
            if value:  # Only update if value is provided
                audio[tag] = value
                click.echo(f"Updated {tag}: {value}")
        
        audio.save()
        click.echo(f"✓ Metadata saved for {filepath.name}")
        return True
    except Exception as e:
        click.echo(f"Error updating metadata: {e}", err=True)
        return False


def rename_file(filepath, new_name):
    """
    Rename an MP3 file.
    
    Args:
        filepath: Current file path
        new_name: New filename (without .mp3 extension)
    
    Returns:
        New Path object if successful, None otherwise
    """
    try:
        # Ensure .mp3 extension
        if not new_name.endswith('.mp3'):
            new_name += '.mp3'
        
        new_path = filepath.parent / new_name
        
        # Check if file already exists
        if new_path.exists():
            click.echo(f"Error: {new_name} already exists!", err=True)
            return None
        
        filepath.rename(new_path)
        click.echo(f"✓ Renamed to: {new_name}")
        return new_path
    except Exception as e:
        click.echo(f"Error renaming file: {e}", err=True)
        return None


def batch_rename_from_metadata(directory, pattern="{artist} - {title}"):
    """
    Rename all MP3 files in directory based on their metadata.
    
    Args:
        directory: Directory containing MP3 files
        pattern: Naming pattern using {artist}, {title}, {album}, {tracknumber}
    """
    mp3_files = list_mp3_files(directory)
    
    if not mp3_files:
        click.echo("No MP3 files found in directory.")
        return
    
    click.echo(f"\nFound {len(mp3_files)} MP3 file(s)")
    click.echo(f"Renaming pattern: {pattern}")
    click.echo("\nProcessing files...")
    
    for filepath in mp3_files:
        try:
            audio = EasyID3(filepath)
            
            # Extract metadata for filename
            replacements = {
                'artist': audio.get('artist', ['Unknown Artist'])[0],
                'title': audio.get('title', ['Unknown Title'])[0],
                'album': audio.get('album', ['Unknown Album'])[0],
                'tracknumber': audio.get('tracknumber', ['00'])[0],
            }
            
            # Create new filename from pattern
            new_name = pattern.format(**replacements)
            
            # Remove invalid filename characters
            invalid_chars = '<>:"/\\|?*'
            for char in invalid_chars:
                new_name = new_name.replace(char, '_')
            
            rename_file(filepath, new_name)
            
        except Exception as e:
            click.echo(f"Error processing {filepath.name}: {e}", err=True)


def interactive_edit(filepath):
    """Interactive metadata editing for a single file."""
    audio = display_metadata(filepath)
    if not audio:
        return
    
    click.echo("\nAvailable tags to edit:")
    click.echo("title, artist, album, albumartist, date, genre, tracknumber, discnumber")
    click.echo("\nEnter new values (press Enter to skip):")
    
    updates = {}
    
    # Common tags
    tags = ['title', 'artist', 'album', 'albumartist', 'date', 'genre', 'tracknumber']
    
    for tag in tags:
        current = audio.get(tag, [''])[0]
        value = click.prompt(f"{tag} [{current}]", default='', show_default=False)
        if value:
            updates[tag] = value
    
    if updates:
        edit_metadata(filepath, updates)
    
    # Ask about renaming
    if click.confirm("\nRename file?", default=False):
        new_name = click.prompt("New filename (without .mp3)", default='')
        if new_name:
            rename_file(filepath, new_name)


def export_metadata_to_csv(directory, output_csv="mp3_metadata.csv"):
    """
    Export metadata from all MP3 files in directory to a CSV file.
    This creates a template that can be edited and re-imported.
    
    Args:
        directory: Directory containing MP3 files
        output_csv: Output CSV filename
    """
    mp3_files = list_mp3_files(directory)
    
    if not mp3_files:
        click.echo("No MP3 files found in directory.")
        return
    
    # CSV columns
    fieldnames = ['filename', 'title', 'artist', 'album', 'albumartist', 
                  'date', 'genre', 'tracknumber', 'discnumber', 'new_filename']
    
    output_path = Path(directory) / output_csv
    
    try:
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for filepath in mp3_files:
                try:
                    audio = EasyID3(filepath)
                    
                    row = {
                        'filename': filepath.name,
                        'title': audio.get('title', [''])[0],
                        'artist': audio.get('artist', [''])[0],
                        'album': audio.get('album', [''])[0],
                        'albumartist': audio.get('albumartist', [''])[0],
                        'date': audio.get('date', [''])[0],
                        'genre': audio.get('genre', [''])[0],
                        'tracknumber': audio.get('tracknumber', [''])[0],
                        'discnumber': audio.get('discnumber', [''])[0],
                        'new_filename': ''  # Leave empty, user can fill in
                    }
                    
                    writer.writerow(row)
                    
                except Exception as e:
                    click.echo(f"Error reading {filepath.name}: {e}", err=True)
        
        click.echo(f"✓ Exported metadata for {len(mp3_files)} files to: {output_path}")
        click.echo(f"\nYou can now:")
        click.echo(f"1. Open {output_csv} in Excel or any spreadsheet program")
        click.echo(f"2. Edit the metadata fields")
        click.echo(f"3. Optionally fill in 'new_filename' column to rename files")
        click.echo(f"4. Save the CSV and use 'import' command to apply changes")
        
        return output_path
        
    except Exception as e:
        click.echo(f"Error creating CSV: {e}", err=True)
        return None


def import_metadata_from_csv(directory, csv_file, apply_changes=False):
    """
    Import and apply metadata from a CSV file to MP3 files.
    
    Args:
        directory: Directory containing MP3 files
        csv_file: Path to CSV file with metadata
        apply_changes: If False, only preview changes. If True, apply them.
    
    CSV Format:
        filename, title, artist, album, albumartist, date, genre, tracknumber, discnumber, new_filename
    """
    directory = Path(directory)
    csv_path = Path(csv_file)
    
    if not csv_path.exists():
        click.echo(f"Error: CSV file not found: {csv_path}", err=True)
        return
    
    try:
        with open(csv_path, 'r', newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            
            # Validate CSV has required columns
            if 'filename' not in reader.fieldnames:
                click.echo("Error: CSV must have 'filename' column", err=True)
                return
            
            changes = []
            errors = []
            
            for row_num, row in enumerate(reader, start=2):  # Start at 2 (header is row 1)
                filename = row.get('filename', '').strip()
                
                if not filename:
                    continue
                
                filepath = directory / filename
                
                if not filepath.exists():
                    errors.append(f"Row {row_num}: File not found: {filename}")
                    continue
                
                # Collect metadata updates
                updates = {}
                metadata_fields = ['title', 'artist', 'album', 'albumartist', 
                                   'date', 'genre', 'tracknumber', 'discnumber']
                
                for field in metadata_fields:
                    value = row.get(field, '').strip()
                    if value:  # Only update if value is provided
                        updates[field] = value
                
                new_filename = row.get('new_filename', '').strip()
                
                changes.append({
                    'filepath': filepath,
                    'updates': updates,
                    'new_filename': new_filename,
                    'row_num': row_num
                })
            
            # Display preview
            click.echo(f"\nFound {len(changes)} file(s) to update")
            click.echo("=" * 70)
            
            for change in changes:
                click.echo(f"\nFile: {change['filepath'].name}")
                
                if change['updates']:
                    click.echo("  Metadata updates:")
                    for key, value in change['updates'].items():
                        click.echo(f"    {key}: {value}")
                
                if change['new_filename']:
                    click.echo(f"  Rename to: {change['new_filename']}")
            
            if errors:
                click.echo("\n⚠ Errors encountered:")
                for error in errors:
                    click.echo(f"  {error}")
            
            # Apply changes if requested
            if apply_changes:
                click.echo("\n" + "=" * 70)
                click.echo("Applying changes...")
                click.echo("=" * 70)
                
                success_count = 0
                
                for change in changes:
                    filepath = change['filepath']
                    click.echo(f"\nProcessing: {filepath.name}")
                    
                    # Update metadata
                    if change['updates']:
                        if edit_metadata(filepath, change['updates']):
                            success_count += 1
                    
                    # Rename file if requested
                    if change['new_filename']:
                        # Update filepath if metadata was changed
                        new_path = rename_file(filepath, change['new_filename'])
                        if new_path:
                            filepath = new_path
                
                click.echo("\n" + "=" * 70)
                click.echo(f"✓ Successfully processed {success_count} file(s)")
                
            else:
                click.echo("\n" + "=" * 70)
                click.echo("DRY RUN - No changes applied")
                click.echo("To apply these changes, run without --dry-run")
            
            return len(changes)
            
    except Exception as e:
        click.echo(f"Error reading CSV: {e}", err=True)
        return None


@click.group()
@click.version_option(version='1.0.0', prog_name='mp3-editor')
def cli():
    """
    MP3 Metadata Editor - Edit ID3 tags and rename MP3 files.
    
    Available metadata fields for patterns:
    {artist}, {title}, {album}, {albumartist}, {tracknumber}, {date}, {genre}
    """
    pass


@cli.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option('-o', '--output', default='mp3_metadata.csv', help='Output CSV filename')
def export(directory, output):
    """Export MP3 metadata to CSV file."""
    result = export_metadata_to_csv(directory, output)
    sys.exit(0 if result else 1)


@cli.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.argument('csv', type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option('--dry-run', is_flag=True, help='Preview changes without applying them')
def import_csv(directory, csv, dry_run):
    """Import metadata from CSV and update MP3 files."""
    if dry_run:
        click.echo("DRY RUN MODE - No changes will be applied")
        click.echo("=" * 70)
        import_metadata_from_csv(directory, csv, apply_changes=False)
        click.echo("\n" + "=" * 70)
        click.echo("To apply these changes, run without --dry-run flag")
        sys.exit(0)
    
    # Apply the changes
    result = import_metadata_from_csv(directory, csv, apply_changes=True)
    sys.exit(0 if result is not None else 1)


@cli.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.argument('pattern')
@click.option('--dry-run', is_flag=True, help='Preview changes without applying them')
def rename(directory, pattern, dry_run):
    """Rename MP3 files based on metadata pattern.
    
    Example patterns:
    
        {tracknumber} - {artist} - {title}
        
        {artist} - {title}
        
        {album}/{tracknumber} - {title}
    """
    mp3_files = list_mp3_files(directory)
    if not mp3_files:
        click.echo("No MP3 files found in directory.")
        sys.exit(1)
    
    # Dry run mode - preview only
    if dry_run:
        click.echo(f"DRY RUN MODE - Renaming pattern: {pattern}")
        click.echo("=" * 70)
        click.echo(f"\nFound {len(mp3_files)} MP3 file(s)\n")
        
        # Show what would be renamed
        for filepath in mp3_files:
            try:
                audio = EasyID3(filepath)
                
                replacements = {
                    'artist': audio.get('artist', ['Unknown Artist'])[0],
                    'title': audio.get('title', ['Unknown Title'])[0],
                    'album': audio.get('album', ['Unknown Album'])[0],
                    'tracknumber': audio.get('tracknumber', ['00'])[0],
                }
                
                new_name = pattern.format(**replacements)
                
                # Remove invalid filename characters
                invalid_chars = '<>:"/\\|?*'
                for char in invalid_chars:
                    new_name = new_name.replace(char, '_')
                
                if not new_name.endswith('.mp3'):
                    new_name += '.mp3'
                
                click.echo(f"{filepath.name}")
                click.echo(f"  → {new_name}\n")
                
            except Exception as e:
                click.echo(f"Error processing {filepath.name}: {e}\n", err=True)
        
        click.echo("=" * 70)
        click.echo("To apply these changes, run without --dry-run flag")
        sys.exit(0)
    
    # Apply the renaming
    batch_rename_from_metadata(directory, pattern)
    sys.exit(0)


if __name__ == "__main__":
    cli()
