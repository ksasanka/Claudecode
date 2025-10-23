# Audio Transcription with Turn-Taking Timestamps

A Python script that transcribes audio files to text with intelligent timestamp detection for speaker turn-taking and conversation pauses.

## Features

- **High-Quality Transcription**: Uses OpenAI's Whisper model for accurate speech-to-text conversion
- **Timestamp Detection**: Includes precise timestamps (HH:MM:SS.mmm format) for each speech segment
- **Turn-Taking Detection**: Automatically identifies speaker turns based on pause duration
- **Pause Duration**: Optionally includes pause lengths between turns
- **Multiple Output Formats**: Save as formatted text or JSON
- **Flexible Configuration**: Adjustable models, pause thresholds, and language settings
- **Multiple Audio Formats**: Supports MP3, WAV, M4A, FLAC, and more

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install openai-whisper torch numpy
```

**Note**: The first run will download the Whisper model (~150MB for base model).

## Usage

### Basic Usage

Transcribe an audio file with default settings:

```bash
python audio_transcriber.py input.wav
```

This will create `input.txt` with the transcription.

### Advanced Options

```bash
# Specify output file
python audio_transcriber.py interview.mp3 -o transcript.txt

# Use a larger model for better accuracy (tiny/base/small/medium/large)
python audio_transcriber.py audio.m4a -m medium

# Adjust pause threshold for turn detection (in seconds)
python audio_transcriber.py conversation.wav -p 2.0

# Specify language to skip auto-detection
python audio_transcriber.py audio.mp3 -l en

# Save JSON output for programmatic use
python audio_transcriber.py audio.wav --json output.json

# Hide pause duration information
python audio_transcriber.py audio.wav --no-pauses

# Use GPU acceleration (if CUDA available)
python audio_transcriber.py audio.wav --device cuda
```

### Command-Line Arguments

- `audio_file`: Path to the audio file (required)
- `-o, --output`: Output text file path (default: `<audio_file>.txt`)
- `-m, --model`: Whisper model size - tiny/base/small/medium/large (default: base)
- `-l, --language`: Language code (e.g., en, es, fr) - auto-detects if not specified
- `-p, --pause-threshold`: Minimum pause duration in seconds to detect turn-taking (default: 1.0)
- `--no-pauses`: Don't include pause duration information
- `--json`: Save JSON output to specified file
- `--device`: Use 'cpu' or 'cuda' (auto-detects by default)

## Output Format

### Text Output

The script generates a well-formatted text file with:

1. **Header**: Audio file information, language, duration, segment count
2. **Timestamped Segments**: Each segment with start/end timestamps
3. **Turn Indicators**: Visual separation between speaking turns
4. **Pause Information**: Duration of pauses between turns
5. **Full Transcript**: Complete text without timestamps at the end

Example output:

```
================================================================================
AUDIO TRANSCRIPTION WITH TIMESTAMPS
================================================================================

Audio File: interview.mp3
Language: en
Duration: 00:05:23.450
Total Segments: 45

================================================================================

Turn 1:
[00:00:00.000 --> 00:00:03.200]
Hello and welcome to today's interview.

[00:00:03.500 --> 00:00:06.800]
We're here to discuss the new project.

--------------------------------------------------------------------------------
[Pause: 1.50s]
--------------------------------------------------------------------------------

Turn 2:
[00:00:08.300 --> 00:00:11.200]
Thank you for having me. I'm excited to share our progress.

...
```

### JSON Output

The JSON format includes structured data for programmatic use:

```json
{
  "audio_file": "interview.mp3",
  "language": "en",
  "duration": 323.45,
  "segments": [
    {
      "id": 0,
      "start": 0.0,
      "end": 3.2,
      "text": "Hello and welcome to today's interview.",
      "is_new_turn": true,
      "pause_before": 0.0
    },
    ...
  ],
  "full_text": "Complete transcription text..."
}
```

## Model Selection

Whisper offers different model sizes with trade-offs between speed and accuracy:

| Model  | Size  | Speed    | Accuracy | Best For              |
|--------|-------|----------|----------|-----------------------|
| tiny   | ~75MB | Fastest  | Good     | Quick testing         |
| base   | ~150MB| Fast     | Better   | General use (default) |
| small  | ~500MB| Medium   | Very Good| High quality needs    |
| medium | ~1.5GB| Slow     | Excellent| Professional use      |
| large  | ~3GB  | Slowest  | Best     | Maximum accuracy      |

## Turn-Taking Detection

The script detects speaker turns by analyzing pauses between speech segments:

- **Default threshold**: 1.0 second
- **Adjustable**: Use `-p` flag to set custom threshold
- **Algorithm**: Compares gap between consecutive segments
- **New turn markers**: Visual separators and turn numbering

### Tuning Pause Threshold

- **Formal speech/interviews**: Use 1.5-2.0 seconds
- **Casual conversation**: Use 0.5-1.0 seconds
- **Overlapping speech**: Use lower values (0.3-0.5 seconds)

## Examples

### Example 1: Transcribe a podcast

```bash
python audio_transcriber.py podcast_episode.mp3 -m small -o podcast_transcript.txt
```

### Example 2: Interview with custom pause detection

```bash
python audio_transcriber.py interview.wav -m medium -p 2.0 --json interview.json
```

### Example 3: Quick transcription on CPU

```bash
python audio_transcriber.py meeting.m4a -m tiny --device cpu
```

## Supported Audio Formats

The script supports all formats compatible with FFmpeg:
- MP3
- WAV
- M4A
- FLAC
- OGG
- AAC
- WMA
- And many more...

## Programmatic Use

You can also import and use the `AudioTranscriber` class in your own Python scripts:

```python
from audio_transcriber import AudioTranscriber

# Initialize transcriber
transcriber = AudioTranscriber(model_size='base')

# Transcribe audio
result = transcriber.transcribe_audio(
    audio_file='input.mp3',
    pause_threshold=1.5
)

# Save to file
transcriber.save_to_text(result, 'output.txt')
transcriber.save_to_json(result, 'output.json')

# Access results programmatically
for segment in result['segments']:
    if segment['is_new_turn']:
        print(f"New speaker at {segment['start']:.2f}s")
    print(f"{segment['text']}")
```

## Performance Tips

1. **Use GPU**: Add `--device cuda` if you have NVIDIA GPU with CUDA installed
2. **Choose appropriate model**: Start with 'base', upgrade to 'small' or 'medium' if needed
3. **Specify language**: Skip auto-detection with `-l en` for faster processing
4. **Audio quality**: Higher quality audio = better transcription accuracy

## Troubleshooting

### Import Error: Missing Packages

```bash
pip install --upgrade openai-whisper torch numpy
```

### CUDA Out of Memory

Use a smaller model or CPU:
```bash
python audio_transcriber.py audio.mp3 -m tiny --device cpu
```

### FFmpeg Not Found

Install FFmpeg:
- **Ubuntu/Debian**: `sudo apt install ffmpeg`
- **macOS**: `brew install ffmpeg`
- **Windows**: Download from [ffmpeg.org](https://ffmpeg.org/)

## License

This project uses OpenAI's Whisper model. Please review Whisper's license for commercial use.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.
