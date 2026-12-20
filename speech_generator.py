
import asyncio
import json
import re

import edge_tts

from pathlib import Path


AUDIO_DIR = Path("audio")

# Natural English neural voice
VOICE = "en-US-AriaNeural"


def clean_filename(text):
    """Create safe filenames for audio segments."""

    text = re.sub(r"[^a-zA-Z0-9_-]", "_", text)
    return text[:40]


async def generate_segment_audio(text, output_path):
    """Generate speech for one translated segment."""

    communicate = edge_tts.Communicate(
        text=text,
        voice=VOICE,
        rate="+0%",
        volume="+0%"
    )

    await communicate.save(str(output_path))


async def generate_all_audio(segments, audio_folder):
    """Generate English speech for every transcript segment."""

    audio_folder.mkdir(parents=True, exist_ok=True)

    results = []

    total = len(segments)

    for index, segment in enumerate(segments, start=1):

        text = segment["text"]

        filename = (
            f"segment_{index:04d}_"
            f"{clean_filename(text)}.mp3"
        )

        output_path = audio_folder / filename

        print(
            f"\nGenerating audio: {index}/{total}"
        )

        try:
            await generate_segment_audio(
                text,
                output_path
            )

            results.append({
                "start": segment["start"],
                "end": segment["end"],
                "text": text,
                "audio_path": str(output_path)
            })

            print(f"Saved: {filename}")

        except Exception as error:
            print(
                f"Failed segment {index}: {error}"
            )
            raise

    return results


def generate_speech(transcript_data):
    """Generate English audio from translated transcript."""

    segments = transcript_data["segments"]

    if not segments:
        raise ValueError("No translated segments found.")

    audio_folder = AUDIO_DIR / "segments"

    print("\nStarting English speech generation...")
    print("Voice:", VOICE)
    print("Total segments:", len(segments))

    results = asyncio.run(
        generate_all_audio(
            segments,
            audio_folder
        )
    )

    metadata_path = AUDIO_DIR / "segments.json"

    with open(
        metadata_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nSpeech generation completed!")
    print("Generated audio files:", len(results))
    print("Metadata saved:", metadata_path)

    return results

# ***I used Microsoft Edge Text-to-Speech with the en-US-AriaNeural 
# ***voice to convert the translated text into English audio. 
#*** Each transcript segment is converted into a separate audio file
