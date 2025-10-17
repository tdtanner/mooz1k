"""Audio source separation using Demucs."""

import os
from pathlib import Path
from typing import Dict, List
import torch
import torchaudio
from demucs.pretrained import get_model
from demucs.apply import apply_model
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioSeparator:
    """Separates audio into individual instrument stems using Demucs."""

    def __init__(self, model_name: str = "htdemucs"):
        """
        Initialize the audio separator.

        Args:
            model_name: Demucs model to use. Options:
                - 'htdemucs' (default): 4-stem (drums, bass, other, vocals)
                - 'htdemucs_ft': Fine-tuned version
                - 'htdemucs_6s': 6-stem version
        """
        logger.info(f"Loading Demucs model: {model_name}")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = get_model(model_name)
        self.model.to(self.device)
        self.model.eval()
        self.sources = self.model.sources
        logger.info(f"Model loaded. Stems: {self.sources}. Device: {self.device}")

    def separate(self, audio_path: str, output_dir: str = "separated") -> Dict[str, str]:
        """
        Separate audio file into individual stems.

        Args:
            audio_path: Path to input audio file
            output_dir: Directory to save separated stems

        Returns:
            Dictionary mapping stem names to file paths
        """
        audio_path = Path(audio_path)
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"Separating audio: {audio_path}")

        # Load audio
        wav, sr = torchaudio.load(str(audio_path))

        # Resample to model's sample rate if needed
        if sr != self.model.samplerate:
            logger.info(f"Resampling from {sr}Hz to {self.model.samplerate}Hz")
            resampler = torchaudio.transforms.Resample(sr, self.model.samplerate)
            wav = resampler(wav)
            sr = self.model.samplerate

        # Move to device
        wav = wav.to(self.device)

        # Ensure stereo
        if wav.shape[0] == 1:
            wav = wav.repeat(2, 1)

        # Apply separation
        logger.info("Applying source separation...")
        with torch.no_grad():
            sources = apply_model(self.model, wav.unsqueeze(0), device=self.device)[0]

        # Save separated stems
        stem_paths = {}
        base_name = audio_path.stem

        for i, source_name in enumerate(self.sources):
            output_path = output_dir / f"{base_name}_{source_name}.wav"
            source_audio = sources[i].cpu()
            torchaudio.save(str(output_path), source_audio, sr)
            stem_paths[source_name] = str(output_path)
            logger.info(f"Saved {source_name}: {output_path}")

        return stem_paths

    def get_available_models(self) -> List[str]:
        """Get list of available Demucs models."""
        return [
            "htdemucs",
            "htdemucs_ft",
            "htdemucs_6s",
            "mdx",
            "mdx_extra",
            "mdx_q",
            "mdx_extra_q"
        ]
