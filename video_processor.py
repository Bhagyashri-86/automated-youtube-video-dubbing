
import subprocess
import wave
from pathlib import Path

OUTPUT_DIR = Path("output")
TEMP_DIR = Path("audio/temp")

SAMPLE_RATE = 44100
CHANNELS = 2
SAMPLE_WIDTH = 2
BYTES_PER_FRAME = CHANNELS * SAMPLE_WIDTH


def get_duration(file_path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(file_path)
        ],
        capture_output=True,
        text=True,
        check=True
    )
    return float(result.stdout.strip())


def write_silence(wav_file, frames):
    chunk_size = SAMPLE_RATE * BYTES_PER_FRAME
    remaining_bytes = frames * BYTES_PER_FRAME

    while remaining_bytes > 0:
        size = min(remaining_bytes, chunk_size)
        wav_file.writeframesraw(b"\x00" * size)
        remaining_bytes -= size


def generate_audio_track(segments, duration, output_wav):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    total_frames = round(duration * SAMPLE_RATE)
    current_frame = 0

    segments = sorted(segments, key=lambda item: item["start"])

    with wave.open(str(output_wav), "wb") as wav_file:
        wav_file.setnchannels(CHANNELS)
        wav_file.setsampwidth(SAMPLE_WIDTH)
        wav_file.setframerate(SAMPLE_RATE)

        for index, segment in enumerate(segments, start=1):
            audio_path = Path(segment["audio_path"])

            if not audio_path.exists():
                raise FileNotFoundError(
                    f"Audio segment not found: {audio_path}"
                )

            start = max(0.0, float(segment["start"]))
            end = min(duration, float(segment["end"]))

            target_duration = end - start

            if target_duration <= 0:
                continue

            start_frame = round(start * SAMPLE_RATE)
            target_frames = round(target_duration * SAMPLE_RATE)

            if start_frame >= total_frames:
                continue

            source_duration = get_duration(audio_path)

            if source_duration <= 0:
                continue

            speed = source_duration / target_duration
            speed = max(0.5, min(2.0, speed))

            command = [
                "ffmpeg", "-hide_banner", "-loglevel", "error",
                "-i", str(audio_path),
                "-af",
                f"atempo={speed:.5f},apad,"
                f"atrim=duration={target_duration:.6f}",
                "-f", "s16le",
                "-acodec", "pcm_s16le",
                "-ar", str(SAMPLE_RATE),
                "-ac", str(CHANNELS),
                "pipe:1"
            ]

            result = subprocess.run(
                command,
                capture_output=True,
                check=True
            )

            pcm = result.stdout

            # Ensure the segment has the expected duration.
            expected_bytes = target_frames * BYTES_PER_FRAME

            if len(pcm) < expected_bytes:
                pcm += b"\x00" * (expected_bytes - len(pcm))
            else:
                pcm = pcm[:expected_bytes]

            # Insert silence between speech segments.
            if start_frame > current_frame:
                gap = min(start_frame - current_frame,
                          total_frames - current_frame)
                write_silence(wav_file, gap)
                current_frame += gap

            # Handle any overlap with the previous segment.
            if start_frame < current_frame:
                overlap = current_frame - start_frame
                pcm = pcm[overlap * BYTES_PER_FRAME:]

            available_frames = total_frames - current_frame
            pcm = pcm[:available_frames * BYTES_PER_FRAME]

            wav_file.writeframesraw(pcm)

            written_frames = len(pcm) // BYTES_PER_FRAME
            current_frame += written_frames

            if index % 25 == 0 or index == len(segments):
                print(
                    f"Prepared audio: {index}/{len(segments)}"
                )

        # Preserve the original video duration.
        if current_frame < total_frames:
            write_silence(wav_file, total_frames - current_frame)

    print(f"\nContinuous audio saved: {output_wav}")


def process_video(video_path, segments):
    video_path = Path(video_path)

    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    if not segments:
        raise ValueError("No audio segments found.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    duration = get_duration(video_path)

    output_path = (
        OUTPUT_DIR / f"{video_path.stem}_dubbed.mp4"
    )

    audio_track = TEMP_DIR / "dubbed_track.wav"

    print(f"Video duration: {duration:.2f} seconds")
    print(f"Total speech segments: {len(segments)}")

    print("\nCreating continuous English audio track...")

    generate_audio_track(
        segments,
        duration,
        audio_track
    )

    print("\nCombining video and English audio...")

    command = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-i", str(audio_track),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-t", str(duration),
        "-movflags", "+faststart",
        str(output_path)
    ]

    subprocess.run(command, check=True)

    print("\nDubbing completed successfully!")
    print(f"Output video: {output_path}")

    return output_path

#**** Using FFmpeg, I combine the generated 
# **audio segments according to their timestamps, 
# *adjust their duration, and merge the final audio with the original video