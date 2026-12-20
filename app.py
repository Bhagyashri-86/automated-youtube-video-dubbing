
import time
import json

from pathlib import Path

from downloader import download_video
from transcriber import transcribe_video
from speech_generator import generate_speech
from video_processor import process_video


def main():
    print("=" * 55)
    print("       AUTOMATED YOUTUBE VIDEO DUBBING SYSTEM")
    print("=" * 55)

    url = input("\nEnter YouTube video URL: ").strip()

    if not url:
        print("Please enter a valid YouTube URL.")
        return

    start_time = time.perf_counter()

    try:
        # Step 1: Download video
        print("\n[1/4] Downloading YouTube video...")
        video_path = download_video(url)

        # Step 2: Transcribe and translate
        print("\n[2/4] Transcribing and translating...")
        transcript_data = transcribe_video(video_path)
        transcri

        # Step 3: Generate English speech
        print("\n[3/4] Generating English speech...")
        audio_segments = generate_speech(transcript_data)

        # Step 4: Create dubbed video
        print("\n[4/4] Creating final dubbed video...")
        output_path = process_video(video_path, audio_segments)

        total_time = time.perf_counter() - start_time

        print("\n" + "=" * 55)
        print("             DUBBING COMPLETED")
        print("=" * 55)

        print(f"\nOriginal video: {video_path}")
        print(f"Dubbed video:   {output_path}")
        print(f"Processing time: {total_time / 60:.2f} minutes")

        print("\nYour dubbed video is ready!")

    except Exception as error:
        print("\nDUBBING FAILED!")
        print(f"Error: {error}")
        raise


if __name__ == "__main__":
    main()

#*** The app.py file is the main entry point. 
# *It accepts the YouTube URL and manages the complete process, 
# *including downloading, transcription, speech generation, and video processing