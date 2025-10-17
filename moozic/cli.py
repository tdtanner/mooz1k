"""Command-line interface for Moozic."""

import argparse
import sys
from pathlib import Path
import logging
from .pipeline import AudioToMidiPipeline
from .downloader import AudioDownloader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Moozic - Convert audio files to multi-track MIDI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert a local audio file to multi-track MIDI
  moozic song.mp3

  # Download from YouTube and convert to MIDI
  moozic "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

  # Download and process without separation (faster)
  moozic "https://youtu.be/VIDEO_ID" --no-separation

  # Adjust detection sensitivity
  moozic song.mp3 --onset 0.3 --frame 0.2

  # Custom output directory
  moozic song.mp3 --output ./my_midis

  # Download as MP3 instead of WAV
  moozic "https://youtube.com/watch?v=VIDEO_ID" --download-format mp3

  # Use different separation model
  moozic song.mp3 --model htdemucs_6s
        """
    )

    parser.add_argument(
        'input',
        help='Input audio file (mp3, wav, flac, etc.) or URL (YouTube, SoundCloud, etc.)'
    )

    parser.add_argument(
        '-o', '--output',
        default='output',
        help='Output directory (default: output)'
    )

    parser.add_argument(
        '--no-separation',
        action='store_true',
        help='Skip instrument separation (faster, single track MIDI)'
    )

    parser.add_argument(
        '--model',
        default='htdemucs',
        choices=['htdemucs', 'htdemucs_ft', 'htdemucs_6s', 'mdx', 'mdx_extra'],
        help='Demucs model for separation (default: htdemucs)'
    )

    parser.add_argument(
        '--onset',
        type=float,
        default=0.5,
        help='Note onset threshold, 0-1 (default: 0.5, lower = more notes)'
    )

    parser.add_argument(
        '--frame',
        type=float,
        default=0.3,
        help='Note frame threshold, 0-1 (default: 0.3, lower = longer notes)'
    )

    parser.add_argument(
        '--no-keep-stems',
        action='store_true',
        help='Delete separated audio stems after processing'
    )

    parser.add_argument(
        '--batch',
        nargs='+',
        help='Process multiple files'
    )

    parser.add_argument(
        '--download-format',
        default='wav',
        choices=['wav', 'mp3', 'flac', 'm4a'],
        help='Audio format for downloads (default: wav)'
    )

    parser.add_argument(
        '--download-quality',
        default='best',
        choices=['best', '320', '192', '128'],
        help='Audio quality for downloads (default: best)'
    )

    args = parser.parse_args()

    # Check if input is a URL or file
    def is_url(string):
        return string.startswith(('http://', 'https://', 'www.'))

    # Handle download if URL
    downloaded_file = None
    if not args.batch and is_url(args.input):
        logger.info("URL detected, downloading audio...")
        try:
            downloader = AudioDownloader(output_dir="downloads")
            download_info = downloader.download(
                args.input,
                format=args.download_format,
                quality=args.download_quality
            )
            downloaded_file = download_info['path']
            args.input = downloaded_file
            logger.info(f"Download complete: {download_info['title']}")
        except Exception as e:
            logger.error(f"Download failed: {e}")
            sys.exit(1)

    # Validate input file
    if not args.batch:
        input_path = Path(args.input)
        if not input_path.exists():
            logger.error(f"Input file not found: {input_path}")
            sys.exit(1)

    # Create pipeline
    logger.info("Initializing Moozic pipeline...")
    pipeline = AudioToMidiPipeline(
        model_name=args.model,
        onset_threshold=args.onset,
        frame_threshold=args.frame,
        separate_stems=not args.no_separation
    )

    try:
        if args.batch:
            # Batch processing
            logger.info(f"Processing {len(args.batch)} files...")
            results = pipeline.batch_process(args.batch, args.output)

            # Summary
            success_count = sum(1 for r in results if 'error' not in r)
            logger.info(f"\nBatch complete: {success_count}/{len(results)} successful")

            for result in results:
                if 'error' in result:
                    logger.error(f"  ✗ {result['input']}: {result['error']}")
                else:
                    logger.info(f"  ✓ {result['input']} -> {result['midi']}")
        else:
            # Single file processing
            result = pipeline.process(
                args.input,
                args.output,
                keep_stems=not args.no_keep_stems
            )

            # Print results
            print("\n" + "="*60)
            print("CONVERSION COMPLETE!")
            print("="*60)
            print(f"Input:  {result['input']}")
            print(f"MIDI:   {result['midi']}")

            if result['stems']:
                print(f"\nSeparated stems:")
                for stem_name, stem_path in result['stems'].items():
                    print(f"  - {stem_name}: {stem_path}")

            print("\nYou can now import the MIDI file into Guitar Pro!")
            print("="*60 + "\n")

    except KeyboardInterrupt:
        logger.info("\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
