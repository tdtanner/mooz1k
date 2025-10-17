"""Audio downloader for YouTube and other online sources."""

from pathlib import Path
from typing import Optional, Dict
import logging
import yt_dlp

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioDownloader:
    """Downloads audio from YouTube and other online sources using yt-dlp."""

    def __init__(self, output_dir: str = "downloads"):
        """
        Initialize the downloader.

        Args:
            output_dir: Directory to save downloaded audio files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def download(
        self,
        url: str,
        format: str = "wav",
        quality: str = "best",
        filename: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Download audio from a URL.

        Args:
            url: YouTube URL or other supported URL
            format: Output audio format (wav, mp3, flac, m4a)
            quality: Audio quality (best, 320, 192, 128)
            filename: Custom filename (without extension). If None, uses video title

        Returns:
            Dictionary with download info including 'path', 'title', 'duration'
        """
        logger.info(f"Downloading audio from: {url}")

        # Configure quality settings
        audio_quality = "0" if quality == "best" else quality

        # Build output template
        if filename:
            output_template = str(self.output_dir / f"{filename}.%(ext)s")
        else:
            output_template = str(self.output_dir / "%(title)s.%(ext)s")

        # Configure yt-dlp options
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': output_template,
            'quiet': False,
            'no_warnings': False,
            'extract_flat': False,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': format,
                'preferredquality': audio_quality,
            }],
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Extract info without downloading first
                info = ydl.extract_info(url, download=False)

                title = info.get('title', 'Unknown')
                duration = info.get('duration', 0)

                logger.info(f"Title: {title}")
                logger.info(f"Duration: {duration}s")

                # Download
                info = ydl.extract_info(url, download=True)

                # Determine the actual output path
                if filename:
                    output_path = self.output_dir / f"{filename}.{format}"
                else:
                    safe_title = self._sanitize_filename(title)
                    output_path = self.output_dir / f"{safe_title}.{format}"

                logger.info(f"Downloaded to: {output_path}")

                return {
                    'path': str(output_path),
                    'title': title,
                    'duration': duration,
                    'url': url,
                    'format': format
                }

        except Exception as e:
            logger.error(f"Download failed: {e}")
            raise

    def download_playlist(
        self,
        url: str,
        format: str = "wav",
        quality: str = "best",
        max_downloads: Optional[int] = None
    ) -> list:
        """
        Download all videos from a playlist.

        Args:
            url: YouTube playlist URL
            format: Output audio format
            quality: Audio quality
            max_downloads: Maximum number of videos to download (None = all)

        Returns:
            List of dictionaries with download info for each video
        """
        logger.info(f"Downloading playlist: {url}")

        audio_quality = "0" if quality == "best" else quality
        output_template = str(self.output_dir / "%(playlist_index)s - %(title)s.%(ext)s")

        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': output_template,
            'quiet': False,
            'no_warnings': False,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': format,
                'preferredquality': audio_quality,
            }],
        }

        if max_downloads:
            ydl_opts['playlistend'] = max_downloads

        results = []

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Extract playlist info
                playlist_info = ydl.extract_info(url, download=False)

                if 'entries' not in playlist_info:
                    raise ValueError("URL does not appear to be a playlist")

                playlist_title = playlist_info.get('title', 'Unknown Playlist')
                total_videos = len(playlist_info['entries'])

                logger.info(f"Playlist: {playlist_title}")
                logger.info(f"Videos: {total_videos}")

                # Download playlist
                ydl.download([url])

                # Collect results
                for i, entry in enumerate(playlist_info['entries'], 1):
                    if max_downloads and i > max_downloads:
                        break

                    if entry:
                        title = entry.get('title', f'Video {i}')
                        safe_title = self._sanitize_filename(title)
                        output_path = self.output_dir / f"{i} - {safe_title}.{format}"

                        results.append({
                            'path': str(output_path),
                            'title': title,
                            'duration': entry.get('duration', 0),
                            'index': i
                        })

                logger.info(f"Downloaded {len(results)} videos from playlist")
                return results

        except Exception as e:
            logger.error(f"Playlist download failed: {e}")
            raise

    def get_info(self, url: str) -> Dict:
        """
        Get video information without downloading.

        Args:
            url: YouTube URL or other supported URL

        Returns:
            Dictionary with video information
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)

                return {
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'uploader': info.get('uploader', 'Unknown'),
                    'view_count': info.get('view_count', 0),
                    'like_count': info.get('like_count', 0),
                    'description': info.get('description', ''),
                    'thumbnail': info.get('thumbnail', ''),
                    'url': url
                }
        except Exception as e:
            logger.error(f"Failed to get info: {e}")
            raise

    def _sanitize_filename(self, filename: str) -> str:
        """
        Remove characters that are invalid in filenames.

        Args:
            filename: Original filename

        Returns:
            Sanitized filename
        """
        # Characters to remove or replace
        invalid_chars = '<>:"/\\|?*'

        for char in invalid_chars:
            filename = filename.replace(char, '_')

        # Limit length
        if len(filename) > 200:
            filename = filename[:200]

        return filename.strip()

    def is_supported_url(self, url: str) -> bool:
        """
        Check if a URL is supported by yt-dlp.

        Args:
            url: URL to check

        Returns:
            True if supported, False otherwise
        """
        try:
            ydl_opts = {'quiet': True, 'no_warnings': True}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.extract_info(url, download=False)
                return True
        except:
            return False

    def get_supported_sites(self) -> list:
        """
        Get list of supported sites.

        Returns:
            List of site names
        """
        # Common sites supported by yt-dlp
        return [
            'YouTube',
            'SoundCloud',
            'Bandcamp',
            'Vimeo',
            'Dailymotion',
            'Mixcloud',
            'Twitter',
            'Instagram',
            'Facebook',
            'TikTok',
            '+ 1000 more sites'
        ]
