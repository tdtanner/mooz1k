# 🎵 Moozic - Audio to MIDI Converter

Convert audio files into multi-track MIDI files with automatic instrument separation. Perfect for creating Guitar Pro tabs from your favorite songs!

## Features

- **Instrument Separation**: Uses Meta's Demucs to separate audio into drums, bass, vocals, and other instruments
- **Accurate Transcription**: Leverages Spotify's Basic Pitch for precise note detection
- **Multi-track MIDI**: Generates MIDI files with separate tracks for each instrument
- **YouTube & Online Downloads**: Download audio from YouTube, SoundCloud, Bandcamp, and 1000+ sites
- **Multiple Interfaces**: Command-line tool and web interface
- **Guitar Pro Ready**: MIDI files can be directly imported into Guitar Pro

## How It Works

1. **Audio Separation**: Demucs splits your audio file into individual instrument stems
2. **Note Detection**: Basic Pitch transcribes each stem to detect notes and timing
3. **MIDI Generation**: Creates a multi-track MIDI file with proper instrument assignments
4. **Import to Guitar Pro**: Open the MIDI file in Guitar Pro for tablature editing

## Installation

### Prerequisites

- Python 3.9 or higher
- ffmpeg (for audio processing)

### Install ffmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html)

### Install Moozic

```bash
# Clone or navigate to the moozic directory
cd moozic

# Install dependencies
pip install -r requirements.txt

# Or install in development mode
pip install -e .
```

## Usage

### Command Line Interface

```bash
# Basic usage - convert a local audio file to multi-track MIDI
moozic song.mp3

# Download from YouTube and convert to MIDI
moozic "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Download from other supported sites (SoundCloud, Bandcamp, etc.)
moozic "https://soundcloud.com/artist/track"

# Download as MP3 instead of WAV (faster download)
moozic "https://youtube.com/watch?v=VIDEO_ID" --download-format mp3

# Download with specific quality
moozic "https://youtube.com/watch?v=VIDEO_ID" --download-quality 320

# Process without separation (faster, single track)
moozic song.mp3 --no-separation

# Adjust detection sensitivity for more/fewer notes
moozic song.mp3 --onset 0.3 --frame 0.2

# Custom output directory
moozic song.mp3 --output ./my_midis

# Use 6-stem separation model
moozic song.mp3 --model htdemucs_6s

# Process multiple files
moozic --batch song1.mp3 song2.wav song3.flac
```

### Web Interface

```bash
# Launch the web interface
python run_web.py

# Launch with public share link
python run_web.py --share

# Custom port
python run_web.py --port 8080
```

Then open your browser to `http://localhost:7860`

The web interface has two tabs:
- **Upload File**: Upload audio files from your computer
- **Download from URL**: Paste a YouTube or other URL to download and convert

### Python API

```python
from moozic.pipeline import AudioToMidiPipeline
from moozic.downloader import AudioDownloader

# Download from YouTube
downloader = AudioDownloader(output_dir="downloads")
download_info = downloader.download(
    "https://www.youtube.com/watch?v=VIDEO_ID",
    format="wav",
    quality="best"
)

# Create pipeline
pipeline = AudioToMidiPipeline(
    model_name="htdemucs",
    onset_threshold=0.5,
    frame_threshold=0.3,
    separate_stems=True
)

# Process downloaded audio file
result = pipeline.process(download_info['path'], output_dir="output")

print(f"Title: {download_info['title']}")
print(f"MIDI file: {result['midi']}")
print(f"Stems: {result['stems']}")
```

## Configuration Options

### Separation Models

- `htdemucs` (default): 4 stems - drums, bass, other, vocals
- `htdemucs_ft`: Fine-tuned version with better quality
- `htdemucs_6s`: 6 stems - adds piano and guitar separation

### Transcription Parameters

- **Onset Threshold** (0-1, default 0.5): Controls note detection sensitivity
  - Lower values = more notes detected (may include noise)
  - Higher values = fewer notes detected (may miss quiet notes)

- **Frame Threshold** (0-1, default 0.3): Controls note duration
  - Lower values = longer notes
  - Higher values = shorter notes

## Tips for Best Results

### For Guitar Tabs
- Enable instrument separation to get individual tracks
- Use high-quality audio files (320kbps MP3 or lossless)
- Songs with clear, distinct instruments work best

### Adjusting Detection
- **Missing notes?** Lower the onset threshold (try 0.3)
- **Too many false notes?** Raise the onset threshold (try 0.7)
- **Notes too short?** Lower the frame threshold
- **Notes overlapping?** Raise the frame threshold

### Performance
- First run downloads AI models (~2GB), subsequent runs are faster
- GPU acceleration automatically used if available (CUDA)
- Disable separation (`--no-separation`) for 5x faster processing

## Project Structure

```
moozic/
├── moozic/
│   ├── __init__.py
│   ├── separator.py      # Demucs audio separation
│   ├── transcriber.py    # Basic Pitch transcription
│   ├── pipeline.py       # Complete processing pipeline
│   ├── downloader.py     # YouTube/online audio downloader
│   ├── cli.py           # Command-line interface
│   └── web.py           # Gradio web interface
├── output/              # Generated MIDI files
├── downloads/           # Downloaded audio files
├── separated/           # Separated audio stems
├── requirements.txt     # Python dependencies
├── pyproject.toml      # Project configuration
└── README.md
```

## Supported Audio Formats

### Local Files
- MP3
- WAV
- FLAC
- OGG
- M4A
- Any format supported by ffmpeg

### Online Sources (via yt-dlp)
- YouTube
- SoundCloud
- Bandcamp
- Vimeo
- Mixcloud
- Dailymotion
- Twitter/X
- Instagram
- TikTok
- 1000+ other sites

## Troubleshooting

### Out of Memory Error
- Try processing without separation: `--no-separation`
- Use a shorter audio clip
- Close other applications

### Poor Transcription Quality
- Check input audio quality
- Adjust onset/frame thresholds
- Try different separation model
- Some instruments (drums, heavily distorted guitar) may not transcribe perfectly

### Models Not Downloading
- Check internet connection
- Models are cached in `~/.cache/torch/hub/`
- First run requires ~2GB download

## Technical Details

### Dependencies
- **Demucs**: State-of-the-art music source separation by Meta AI
- **Basic Pitch**: Audio-to-MIDI transcription by Spotify
- **yt-dlp**: Universal video/audio downloader
- **PyTorch**: Deep learning framework
- **Gradio**: Web interface framework

### Performance
- Separation: ~30-60 seconds for a 3-minute song (CPU)
- Transcription: ~10-20 seconds per stem
- GPU acceleration reduces processing time by 3-5x

## Limitations

- Polyphonic transcription (multiple notes at once) works best for piano/guitar
- Drums transcription may be imperfect
- Very complex or distorted audio may have reduced accuracy
- MIDI doesn't capture all nuances (vibrato, bends, etc.)

## License

This project uses the following open-source libraries:
- Demucs (MIT License)
- Basic Pitch (Apache 2.0)
- All other dependencies are listed in requirements.txt

## Contributing

Contributions welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Share your results

## Acknowledgments

- Meta AI for Demucs
- Spotify for Basic Pitch
- yt-dlp contributors for the universal downloader
- The open-source audio ML community
