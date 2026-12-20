# Automated YouTube Video Dubbing System

An AI-powered video dubbing application built with Python that downloads YouTube videos, converts speech into English, generates English voice audio, and combines it with the original video.

## Project Overview

This project automates the video dubbing process using speech recognition, AI-based transcription and translation, text-to-speech technology, and video processing.

It supports both short and long videos through chunk-based audio processing.

## System Architecture

The application follows a sequential video dubbing pipeline.

```mermaid
flowchart TD
    A["YouTube Video URL"] --> B["yt-dlp: Download Video"]
    B --> C["FFmpeg: Extract Audio"]
    C --> D["Split Audio into 10-Minute Chunks"]
    D --> E["OpenAI Whisper: Transcription and English Translation"]
    E --> F["Timestamped Transcript Segments"]
    F --> G["Edge TTS: Generate English Speech"]
    G --> H["Align Audio Using Timestamps"]
    H --> I["FFmpeg: Merge Audio with Original Video"]
    I --> J["Final Dubbed MP4 Video"]

    style A fill:#dbeafe,stroke:#2563eb,color:#111827
    style J fill:#dcfce7,stroke:#16a34a,color:#111827
```

### Workflow Explanation

1. **Video Download:** yt-dlp downloads the video from YouTube.
2. **Audio Processing:** FFmpeg extracts audio and divides long audio into smaller chunks.
3. **Transcription:** Whisper converts speech into English text while preserving timestamps.
4. **Speech Generation:** Edge TTS generates English voice audio for each transcript segment.
5. **Audio Alignment:** Generated speech is adjusted to fit the original segment timings.
6. **Video Processing:** FFmpeg combines the generated audio with the original video and exports the final MP4.

## Features

- Download videos from YouTube using yt-dlp.
- Extract and process audio using FFmpeg.
- Transcribe and translate speech into English using OpenAI Whisper.
- Generate English speech using Microsoft Edge TTS.
- Preserve transcript timestamps for audio alignment.
- Process long videos in smaller chunks.
- Combine generated audio with the original video.
- Export the final dubbed video in MP4 format.

## Technologies Used

- Python
- OpenAI Whisper
- Microsoft Edge TTS
- FFmpeg and FFprobe
- yt-dlp
- asyncio
- JSON

## Project Structure

```text
youtube-dubbing/
│
├── app.py
├── downloader.py
├── transcriber.py
├── translator.py
├── speech_generator.py
├── video_processor.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── audio/
├── downloads/
├── output/
└── transcripts/
```

The audio, downloads, output, and transcripts folders contain generated files and are excluded from GitHub.

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd youtube-dubbing
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install FFmpeg

Install FFmpeg and ensure that `ffmpeg` and `ffprobe` are available in your system PATH.

## How to Run

Execute the main Python application:

```bash
python app.py
```

Enter a valid YouTube video URL when prompted.

The application performs the downloading, transcription, speech generation, and video processing stages.

The final dubbed MP4 video is saved in the `output` folder.

## Voice Configuration

The project uses the Microsoft Edge TTS voice:

`en-US-AriaNeural`

## Processing Details

The system was tested on two YouTube videos:

| Test   |               Video duration | Processing time |
| ------ | ---------------------------: | --------------: |
| Test 1 |        34 minutes 50 seconds |   22.31 minutes |
| Test 2 | 2 hours 22 minutes 8 seconds |  162.87 minutes |

Processing times were measured on a CPU-based system and may vary depending on hardware and internet speed.

## Key Technical Decisions

- Used Whisper for speech recognition and English translation.
- Used chunk-based processing to handle long videos.
- Preserved timestamps to align generated speech with the original video.
- Used Edge TTS for English speech generation.
- Used FFmpeg for audio and video synchronization.
- Used CPU-compatible Whisper inference with FP16 disabled.

## Future Improvements

- Support multiple target languages.
- Improve voice synchronization and natural speech timing.
- Add a graphical user interface.
- Implement automatic retry and resume support.
- Improve processing speed for long videos.

## Project Demo

Watch the screen recording to understand the project architecture, implementation, and working.

[Watch Project Demonstration](https://drive.google.com/drive/u/0/folders/1BJRjN8gwMCt4KbR6Zk0ACAL8iXvw1ecF)

## Author

**Bhagyashri Nimbalkar**

Python Developer | AI and Machine Learning Enthusiast
