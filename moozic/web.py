"""Web interface for Moozic using Gradio."""

import gradio as gr
from pathlib import Path
import logging
from .pipeline import AudioToMidiPipeline
from .downloader import AudioDownloader

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_interface():
    """Create and configure the Gradio interface."""

    pipeline = None
    downloader = AudioDownloader(output_dir="downloads")

    def download_and_process(
        url,
        download_format,
        separate_stems,
        model_name,
        onset_threshold,
        frame_threshold,
        progress=gr.Progress()
    ):
        """Download from URL and process to MIDI."""
        nonlocal pipeline

        if not url or url.strip() == "":
            return None, "Please enter a URL."

        try:
            # Download
            progress(0, desc="Downloading audio...")
            download_info = downloader.download(
                url,
                format=download_format,
                quality="best"
            )

            progress(0.3, desc="Initializing...")

            # Initialize pipeline
            pipeline = AudioToMidiPipeline(
                model_name=model_name,
                onset_threshold=onset_threshold,
                frame_threshold=frame_threshold,
                separate_stems=separate_stems
            )

            progress(0.4, desc="Processing audio...")

            # Process
            result = pipeline.process(
                download_info['path'],
                output_dir="output",
                keep_stems=True
            )

            progress(1.0, desc="Complete!")

            # Status message
            status = f"✓ Conversion complete!\n\n"
            status += f"Title: {download_info['title']}\n"
            status += f"Duration: {download_info['duration']}s\n"
            status += f"MIDI: {Path(result['midi']).name}\n"

            if result['stems']:
                status += f"\nSeparated {len(result['stems'])} stems:\n"
                for stem_name in result['stems'].keys():
                    status += f"  - {stem_name}\n"

            status += "\nYou can now download and import the MIDI into Guitar Pro!"

            return result['midi'], status

        except Exception as e:
            logger.error(f"Error: {e}", exc_info=True)
            return None, f"Error: {str(e)}"

    def process_audio(
        audio_file,
        separate_stems,
        model_name,
        onset_threshold,
        frame_threshold,
        progress=gr.Progress()
    ):
        """Process audio file and return MIDI."""
        nonlocal pipeline

        if audio_file is None:
            return None, "Please upload an audio file."

        try:
            progress(0, desc="Initializing...")

            # Initialize pipeline with current settings
            pipeline = AudioToMidiPipeline(
                model_name=model_name,
                onset_threshold=onset_threshold,
                frame_threshold=frame_threshold,
                separate_stems=separate_stems
            )

            progress(0.2, desc="Processing audio...")

            # Process the audio
            result = pipeline.process(
                audio_file,
                output_dir="output",
                keep_stems=True
            )

            progress(1.0, desc="Complete!")

            # Prepare status message
            status = f"✓ Conversion complete!\n\n"
            status += f"Input: {Path(result['input']).name}\n"
            status += f"MIDI: {Path(result['midi']).name}\n"

            if result['stems']:
                status += f"\nSeparated {len(result['stems'])} stems:\n"
                for stem_name in result['stems'].keys():
                    status += f"  - {stem_name}\n"

            status += "\nYou can now download and import the MIDI into Guitar Pro!"

            return result['midi'], status

        except Exception as e:
            logger.error(f"Error processing audio: {e}", exc_info=True)
            return None, f"Error: {str(e)}"

    # Create the interface
    with gr.Blocks(title="Moozic - Audio to MIDI") as app:
        gr.Markdown("""
        # 🎵 Moozic - Audio to MIDI Converter

        Convert audio files into multi-track MIDI files with automatic instrument separation.
        Perfect for creating Guitar Pro tabs from your favorite songs!

        ## How it works:
        1. **Upload** an audio file OR **paste a URL** (YouTube, SoundCloud, etc.)
        2. **Configure** separation and transcription settings
        3. **Download** the generated MIDI file
        4. **Import** into Guitar Pro or any MIDI editor
        """)

        with gr.Tabs():
            with gr.Tab("Upload File"):
                with gr.Row():
                    with gr.Column():
                        audio_input = gr.Audio(
                            label="Upload Audio File",
                            type="filepath",
                            sources=["upload"]
                        )

                        gr.Markdown("### Settings")

                        separate_stems = gr.Checkbox(
                            label="Separate Instruments",
                            value=True,
                            info="Enable to create multi-track MIDI with separated instruments"
                        )

                        model_name = gr.Dropdown(
                            label="Separation Model",
                            choices=["htdemucs", "htdemucs_ft", "htdemucs_6s"],
                            value="htdemucs",
                            info="htdemucs: 4 stems (drums, bass, other, vocals)"
                        )

                        with gr.Row():
                            onset_threshold = gr.Slider(
                                label="Note Detection Sensitivity",
                                minimum=0.1,
                                maximum=0.9,
                                value=0.5,
                                step=0.05,
                                info="Lower = more notes detected"
                            )

                            frame_threshold = gr.Slider(
                                label="Note Duration Sensitivity",
                                minimum=0.1,
                                maximum=0.9,
                                value=0.3,
                                step=0.05,
                                info="Lower = longer notes"
                            )

                        convert_btn = gr.Button("Convert to MIDI", variant="primary", size="lg")

                    with gr.Column():
                        status_output = gr.Textbox(
                            label="Status",
                            placeholder="Upload a file and click Convert...",
                            lines=10
                        )

                        midi_output = gr.File(
                            label="Download MIDI File"
                        )

            with gr.Tab("Download from URL"):
                with gr.Row():
                    with gr.Column():
                        url_input = gr.Textbox(
                            label="Video URL",
                            placeholder="https://www.youtube.com/watch?v=...",
                            info="Supports YouTube, SoundCloud, Bandcamp, and 1000+ sites"
                        )

                        download_format = gr.Radio(
                            label="Audio Format",
                            choices=["wav", "mp3", "flac"],
                            value="wav",
                            info="WAV recommended for best quality"
                        )

                        gr.Markdown("### Settings")

                        separate_stems_url = gr.Checkbox(
                            label="Separate Instruments",
                            value=True,
                            info="Enable to create multi-track MIDI with separated instruments"
                        )

                        model_name_url = gr.Dropdown(
                            label="Separation Model",
                            choices=["htdemucs", "htdemucs_ft", "htdemucs_6s"],
                            value="htdemucs",
                            info="htdemucs: 4 stems (drums, bass, other, vocals)"
                        )

                        with gr.Row():
                            onset_threshold_url = gr.Slider(
                                label="Note Detection Sensitivity",
                                minimum=0.1,
                                maximum=0.9,
                                value=0.5,
                                step=0.05,
                                info="Lower = more notes detected"
                            )

                            frame_threshold_url = gr.Slider(
                                label="Note Duration Sensitivity",
                                minimum=0.1,
                                maximum=0.9,
                                value=0.3,
                                step=0.05,
                                info="Lower = longer notes"
                            )

                        download_btn = gr.Button("Download & Convert", variant="primary", size="lg")

                    with gr.Column():
                        status_output_url = gr.Textbox(
                            label="Status",
                            placeholder="Paste a URL and click Download & Convert...",
                            lines=10
                        )

                        midi_output_url = gr.File(
                            label="Download MIDI File"
                        )

        gr.Markdown("""
        ### Tips:
        - **For guitar tabs**: Enable separation to get individual instrument tracks
        - **Faster processing**: Disable separation for a single-track MIDI
        - **Missing notes?**: Lower the detection sensitivity
        - **Too many notes?**: Increase the detection sensitivity
        - **Best results**: Use high-quality audio files with clear instrumentation
        """)

        # Wire up the file upload conversion
        convert_btn.click(
            fn=process_audio,
            inputs=[
                audio_input,
                separate_stems,
                model_name,
                onset_threshold,
                frame_threshold
            ],
            outputs=[midi_output, status_output]
        )

        # Wire up the URL download & conversion
        download_btn.click(
            fn=download_and_process,
            inputs=[
                url_input,
                download_format,
                separate_stems_url,
                model_name_url,
                onset_threshold_url,
                frame_threshold_url
            ],
            outputs=[midi_output_url, status_output_url]
        )

    return app


def launch(share=False, server_port=7860):
    """Launch the web interface."""
    logger.info("Starting Moozic web interface...")
    app = create_interface()
    app.launch(share=share, server_port=server_port)


if __name__ == '__main__':
    launch()
