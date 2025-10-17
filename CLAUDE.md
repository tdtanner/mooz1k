# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Moozic is an audio-to-MIDI transcription tool that separates songs into instrument tracks and converts them to multi-track MIDI files for Guitar Pro import. It combines Meta's Demucs (audio source separation) with Spotify's Basic Pitch (audio-to-MIDI transcription).

## Core Architecture

### Processing Pipeline (moozic/pipeline.py)
The main workflow orchestrates:
1. **Audio Separation** → Demucs splits audio into instrument stems
2. **Transcription** → Basic Pitch converts each stem to MIDI
3. **Combination** → Merges into multi-track MIDI with proper instrument assignments

### Key Components

- **separator.py**: Wraps Demucs for instrument separation
  - Handles device detection (CUDA/CPU)
  - Manages audio resampling to model's sample rate
  - Returns dict of stem_name → file_path

- **transcriber.py**: Wraps Basic Pitch for note detection
  - `transcribe_audio()`: Single file → single MIDI
  - `transcribe_stems()`: Multiple stems → multi-track MIDI
  - `_get_program_for_stem()`: Maps instrument names to GM MIDI programs

- **pipeline.py**: End-to-end processing
  - `process()`: Main entry point for single file
  - `batch_process()`: Handle multiple files
  - Manages output directory structure

- **cli.py**: Command-line interface using argparse
- **web.py**: Gradio web UI with real-time progress

## Common Development Tasks

### Running Tests
```bash
# Manual test with a sample file
python -m moozic.cli test_samples/song.mp3 --output test_output

# Test without separation (faster)
python -m moozic.cli test_samples/song.mp3 --no-separation

# Test web interface
python run_web.py
```

### Installing Dependencies
```bash
# Install in development mode
pip install -e .

# Or use requirements.txt
pip install -r requirements.txt
```

### Adding New Features

When modifying the pipeline:
1. Audio processing changes go in `separator.py`
2. MIDI generation changes go in `transcriber.py`
3. Workflow/orchestration changes go in `pipeline.py`
4. Keep CLI and web interfaces in sync

### Model Selection

Demucs models trade speed vs quality:
- `htdemucs`: Fast, 4 stems (drums/bass/other/vocals)
- `htdemucs_ft`: Better quality, same stems
- `htdemucs_6s`: Slower, 6 stems (adds piano/guitar)

## Important Notes

### First Run Behavior
- Models auto-download on first use (~2GB)
- Cached in `~/.cache/torch/hub/`
- Subsequent runs are much faster

### Memory Management
- Demucs loads entire model into memory
- For long songs or low-RAM systems, may need to:
  - Skip separation (`separate_stems=False`)
  - Process shorter clips
  - Use CPU instead of GPU for memory-constrained GPUs

### MIDI Program Numbers
The `_get_program_for_stem()` function uses General MIDI standards. When adding new stem types, ensure proper GM program assignment.

### Audio I/O
- Uses torchaudio for loading/saving
- Automatically handles resampling
- Always ensures stereo output for Demucs

## Configuration

Key parameters users adjust:
- `onset_threshold` (0-1): Note detection sensitivity (lower = more notes)
- `frame_threshold` (0-1): Note duration (lower = longer notes)
- `model_name`: Demucs model choice
- `separate_stems`: Enable/disable separation

## File Structure

```
moozic/
├── moozic/              # Main package
│   ├── separator.py     # Demucs wrapper
│   ├── transcriber.py   # Basic Pitch wrapper
│   ├── pipeline.py      # Processing orchestration
│   ├── cli.py          # CLI interface
│   └── web.py          # Gradio interface
├── output/             # Default MIDI output location
├── separated/          # Temporary audio stems
└── run_web.py         # Web UI launcher
```

## Dependencies

Core libraries:
- **demucs**: Audio source separation
- **basic-pitch**: Audio-to-MIDI transcription
- **torch/torchaudio**: Deep learning framework
- **mido**: MIDI file manipulation
- **gradio**: Web interface

## Known Limitations

- Polyphonic transcription quality varies by instrument
- Drums/percussion MIDI may be imperfect
- Heavily distorted audio reduces accuracy
- MIDI cannot represent all musical nuances (vibrato, bends)
