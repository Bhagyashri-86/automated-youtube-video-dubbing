
import yt_dlp
from pathlib import Path


DOWNLOAD_DIR = Path("downloads")


def download_video(url):
    """
    Download a YouTube video and return its local file path.
    """

    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

    options = {
        "format": "bestvideo+bestaudio/best",
        "outtmpl": str(DOWNLOAD_DIR / "%(title).150s.%(ext)s"),
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "progress_hooks": [progress_hook],
        "retries": 5,
        "fragment_retries": 5,
    }

    try:
        print("\nStarting video download...")

        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)

            filepath = Path(ydl.prepare_filename(info))
            filepath = filepath.with_suffix(".mp4")

            if not filepath.exists():
                # Handle cases where yt-dlp retained another extension.
                filepath = Path(ydl.prepare_filename(info))

            if not filepath.exists():
                raise FileNotFoundError(
                    "Downloaded video file was not found."
                )

            print("\nDownload completed successfully!")
            print(f"Video: {filepath}")

            return filepath

    except Exception as error:
        print(f"\nDownload failed: {error}")
        raise


def progress_hook(data):
    """
    Display download progress.
    """

    if data["status"] == "downloading":
        percentage = data.get("_percent_str", "0%")
        speed = data.get("_speed_str", "Unknown")
        print(
            f"\rDownloading: {percentage} | Speed: {speed}",
            end="",
            flush=True
        )

    elif data["status"] == "finished":
        print("\nDownload finished. Processing video...")
