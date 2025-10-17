"""Audio to MIDI transcription using Basic Pitch."""

import os
from pathlib import Path
from typing import Dict, Optional
import logging
from basic_pitch.inference import predict
from basic_pitch import ICASSP_2022_MODEL_PATH
import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioTranscriber:
    """Transcribes audio to MIDI using Basic Pitch."""

    def __init__(self, onset_threshold: float = 0.5, frame_threshold: float = 0.3):
        """
        Initialize the transcriber.

        Args:
            onset_threshold: Threshold for note onset detection (0-1)
            frame_threshold: Threshold for note frame detection (0-1)
        """
        self.onset_threshold = onset_threshold
        self.frame_threshold = frame_threshold
        logger.info(f"Transcriber initialized with onset={onset_threshold}, frame={frame_threshold}")

    def transcribe_audio(
        self,
        audio_path: str,
        output_path: Optional[str] = None,
        instrument_name: str = "Piano"
    ) -> str:
        """
        Transcribe a single audio file to MIDI.

        Args:
            audio_path: Path to audio file
            output_path: Path to save MIDI file (optional)
            instrument_name: Name for the MIDI track

        Returns:
            Path to the generated MIDI file
        """
        audio_path = Path(audio_path)

        if output_path is None:
            output_path = audio_path.with_suffix('.mid')
        else:
            output_path = Path(output_path)

        logger.info(f"Transcribing {audio_path} -> {output_path}")

        # Run Basic Pitch prediction
        model_output, midi_data, note_events = predict(
            str(audio_path),
            onset_threshold=self.onset_threshold,
            frame_threshold=self.frame_threshold,
            model_or_model_path=ICASSP_2022_MODEL_PATH
        )

        # Save MIDI file
        midi_data.write(str(output_path))
        logger.info(f"Saved MIDI: {output_path}")

        return str(output_path)

    def transcribe_stems(
        self,
        stem_paths: Dict[str, str],
        output_path: str = "output/combined.mid"
    ) -> str:
        """
        Transcribe multiple stems and combine into a single multi-track MIDI file.

        Args:
            stem_paths: Dictionary mapping stem names to audio file paths
            output_path: Path to save the combined MIDI file

        Returns:
            Path to the combined MIDI file
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        logger.info(f"Transcribing {len(stem_paths)} stems to multi-track MIDI")

        # Create combined MIDI file
        combined_midi = MidiFile()
        combined_midi.ticks_per_beat = 480

        # Transcribe each stem
        for stem_name, audio_path in stem_paths.items():
            logger.info(f"Transcribing {stem_name}...")

            # Transcribe this stem
            temp_midi_path = Path(audio_path).with_suffix('.mid')
            self.transcribe_audio(audio_path, str(temp_midi_path), stem_name)

            # Load the transcribed MIDI
            stem_midi = MidiFile(str(temp_midi_path))

            # Add tracks from this stem to combined MIDI
            for track in stem_midi.tracks:
                new_track = MidiTrack()

                # Add track name
                new_track.append(MetaMessage('track_name', name=f"{stem_name}", time=0))

                # Set instrument based on stem type
                program = self._get_program_for_stem(stem_name)
                new_track.append(Message('program_change', program=program, time=0))

                # Copy all messages from original track
                for msg in track:
                    if not msg.is_meta or msg.type != 'track_name':
                        new_track.append(msg.copy())

                combined_midi.tracks.append(new_track)

            # Clean up temp file
            temp_midi_path.unlink()

        # Save combined MIDI
        combined_midi.save(str(output_path))
        logger.info(f"Saved combined MIDI with {len(combined_midi.tracks)} tracks: {output_path}")

        return str(output_path)

    def _get_program_for_stem(self, stem_name: str) -> int:
        """
        Get appropriate MIDI program number for a stem type.

        Args:
            stem_name: Name of the stem

        Returns:
            MIDI program number (0-127)
        """
        # General MIDI program numbers
        program_map = {
            'drums': 0,      # Acoustic Grand Piano (drums use channel 10 in GM)
            'bass': 33,      # Acoustic Bass
            'vocals': 54,    # Synth Voice
            'other': 27,     # Clean Guitar
            'guitar': 24,    # Acoustic Guitar (nylon)
            'piano': 0,      # Acoustic Grand Piano
            'strings': 48,   # String Ensemble 1
            'brass': 61,     # Brass Section
            'synth': 80,     # Square Lead
        }

        # Match stem name to program (case-insensitive)
        stem_lower = stem_name.lower()
        for key, program in program_map.items():
            if key in stem_lower:
                return program

        return 0  # Default to piano

    def adjust_thresholds(self, onset: float, frame: float):
        """
        Adjust detection thresholds.

        Lower thresholds = more notes detected (may include noise)
        Higher thresholds = fewer notes detected (may miss quiet notes)

        Args:
            onset: Note onset threshold (0-1)
            frame: Note frame threshold (0-1)
        """
        self.onset_threshold = onset
        self.frame_threshold = frame
        logger.info(f"Thresholds adjusted: onset={onset}, frame={frame}")
