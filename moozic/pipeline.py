"""Complete audio-to-MIDI pipeline combining separation and transcription."""

from pathlib import Path
from typing import Dict, Optional
import logging
from .separator import AudioSeparator
from .transcriber import AudioTranscriber

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioToMidiPipeline:
    """Complete pipeline for converting audio to multi-track MIDI."""

    def __init__(
        self,
        model_name: str = "htdemucs",
        onset_threshold: float = 0.5,
        frame_threshold: float = 0.3,
        separate_stems: bool = True
    ):
        """
        Initialize the pipeline.

        Args:
            model_name: Demucs model to use for separation
            onset_threshold: Note onset detection threshold
            frame_threshold: Note frame detection threshold
            separate_stems: Whether to separate into stems first
        """
        self.separate_stems = separate_stems
        self.separator = AudioSeparator(model_name) if separate_stems else None
        self.transcriber = AudioTranscriber(onset_threshold, frame_threshold)
        logger.info(f"Pipeline initialized (separation={'ON' if separate_stems else 'OFF'})")

    def process(
        self,
        audio_path: str,
        output_dir: str = "output",
        keep_stems: bool = True
    ) -> Dict[str, str]:
        """
        Process an audio file and generate MIDI.

        Args:
            audio_path: Path to input audio file
            output_dir: Directory for output files
            keep_stems: Whether to keep separated audio stems

        Returns:
            Dictionary with paths to generated files
        """
        audio_path = Path(audio_path)
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"Processing: {audio_path}")

        results = {
            'input': str(audio_path),
            'midi': None,
            'stems': {}
        }

        if self.separate_stems:
            # Separate audio into stems
            separated_dir = output_dir / "separated"
            stem_paths = self.separator.separate(str(audio_path), str(separated_dir))
            results['stems'] = stem_paths

            # Transcribe all stems to multi-track MIDI
            midi_path = output_dir / f"{audio_path.stem}_multi.mid"
            combined_midi = self.transcriber.transcribe_stems(stem_paths, str(midi_path))
            results['midi'] = combined_midi

            # Optionally remove stem files
            if not keep_stems:
                logger.info("Removing temporary stem files...")
                for stem_path in stem_paths.values():
                    Path(stem_path).unlink()
                results['stems'] = {}
        else:
            # Direct transcription without separation
            midi_path = output_dir / f"{audio_path.stem}.mid"
            results['midi'] = self.transcriber.transcribe_audio(str(audio_path), str(midi_path))

        logger.info(f"Pipeline complete! MIDI saved to: {results['midi']}")
        return results

    def batch_process(self, audio_files: list, output_dir: str = "output") -> list:
        """
        Process multiple audio files.

        Args:
            audio_files: List of audio file paths
            output_dir: Directory for output files

        Returns:
            List of result dictionaries
        """
        results = []
        for audio_file in audio_files:
            try:
                result = self.process(audio_file, output_dir)
                results.append(result)
            except Exception as e:
                logger.error(f"Error processing {audio_file}: {e}")
                results.append({
                    'input': audio_file,
                    'error': str(e)
                })
        return results
