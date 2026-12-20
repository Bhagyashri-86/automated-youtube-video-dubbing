
import json
import subprocess
import whisper

from pathlib import Path


TRANSCRIPT_DIR = Path("transcripts")
CHUNK_DIR = Path("audio/chunks")

CHUNK_SECONDS = 600  # 10 minutes

_model = None
_loaded_model_name = None


def load_whisper_model(model_name="base"):
    global _model, _loaded_model_name

    if _model is None or _loaded_model_name != model_name:
        print(f"\nLoading Whisper model: {model_name}")
        _model = whisper.load_model(model_name)
        _loaded_model_name = model_name
        print("Whisper model loaded successfully!")

    return _model


def get_video_duration(video_path):
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(video_path)
        ],
        capture_output=True,
        text=True,
        check=True
    )

    return float(result.stdout.strip())


def extract_audio_chunk(video_path, start_time, duration, output_path):
    command = [
        "ffmpeg",
        "-y",
        "-ss", str(start_time),
        "-i", str(video_path),
        "-t", str(duration),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        str(output_path)
    ]

    subprocess.run(
        command,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True
    )


def save_transcript(transcript_data, output_path):
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            transcript_data,
            file,
            indent=4,
            ensure_ascii=False
        )


def transcribe_video(video_path, model_name="base"):
    video_path = Path(video_path)

    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    TRANSCRIPT_DIR.mkdir(parents=True, exist_ok=True)

    # Separate chunk folder for each video
    video_chunk_dir = CHUNK_DIR / video_path.stem
    video_chunk_dir.mkdir(parents=True, exist_ok=True)

    model = load_whisper_model(model_name)

    video_duration = get_video_duration(video_path)

    total_chunks = int(
        (video_duration + CHUNK_SECONDS - 1) // CHUNK_SECONDS
    )

    print(f"\nVideo duration: {video_duration:.2f} seconds")
    print(f"Total chunks: {total_chunks}")

    all_segments = []
    detected_languages = []

    output_path = (
        TRANSCRIPT_DIR / f"{video_path.stem}_english.json"
    )

    transcript_data = {
        "video": video_path.name,
        "source_language": "unknown",
        "target_language": "en",
        "duration": round(video_duration, 3),
        "segments": all_segments
    }

    for chunk_number in range(total_chunks):

        start_time = chunk_number * CHUNK_SECONDS

        chunk_duration = min(
            CHUNK_SECONDS,
            video_duration - start_time
        )

        chunk_path = (
            video_chunk_dir /
            f"chunk_{chunk_number + 1:04d}.wav"
        )

        print(
            f"\nProcessing chunk {chunk_number + 1}/{total_chunks}"
        )

        extract_audio_chunk(
            video_path,
            start_time,
            chunk_duration,
            chunk_path
        )

        result = model.transcribe(
            str(chunk_path),
            task="translate",
            verbose=False,
            fp16=False
        )

        language = result.get("language", "unknown")
        detected_languages.append(language)

        for segment in result["segments"]:
            text = segment["text"].strip()

            if not text:
                continue

            all_segments.append({
                "start": round(
                    start_time + segment["start"], 3
                ),
                "end": round(
                    start_time + segment["end"], 3
                ),
                "text": text
            })

        if detected_languages:
            transcript_data["source_language"] = (
                detected_languages[0]
            )

        # Save progress after every completed chunk
        save_transcript(transcript_data, output_path)

        print(
            f"Chunk completed. "
            f"Total segments: {len(all_segments)}"
        )
        print(f"Progress saved: {output_path}")

    print("\nTranscription completed!")
    print(f"Detected language: {transcript_data['source_language']}")
    print(f"Total English segments: {len(all_segments)}")
    print(f"Transcript saved: {output_path}")

    return transcript_data

#** I used yt-dlp to download videos and OpenAI Whisper for speech recognition and 
# *translation into English. I process long videos in 10-minute chunks 
# *to make processing manageable and preserve timestamps.