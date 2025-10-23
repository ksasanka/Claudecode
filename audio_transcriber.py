#!/usr/bin/env python3
"""
Audio Transcriber with Turn-Taking Timestamps

This script transcribes audio files and includes timestamps for speech segments,
detecting natural pauses and turn-taking in conversations.

Requirements:
    - openai-whisper
    - torch
    - numpy

Install with: pip install openai-whisper torch numpy
"""

import argparse
import json
import sys
from datetime import timedelta
from pathlib import Path
from typing import List, Dict, Optional

try:
    import whisper
    import numpy as np
except ImportError as e:
    print(f"Error: Missing required package: {e}")
    print("Please install required packages:")
    print("pip install openai-whisper torch numpy")
    sys.exit(1)


class AudioTranscriber:
    """Transcribes audio files with timestamp detection for turn-taking."""

    def __init__(self, model_size: str = "base", device: Optional[str] = None):
        """
        Initialize the transcriber with a Whisper model.

        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
            device: Device to run on ('cpu' or 'cuda'). Auto-detects if None.
        """
        print(f"Loading Whisper {model_size} model...")
        self.model = whisper.load_model(model_size, device=device)
        print("Model loaded successfully!")

    def format_timestamp(self, seconds: float) -> str:
        """
        Convert seconds to HH:MM:SS.mmm format.

        Args:
            seconds: Time in seconds

        Returns:
            Formatted timestamp string
        """
        td = timedelta(seconds=seconds)
        total_seconds = int(td.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        secs = total_seconds % 60
        milliseconds = int((seconds - int(seconds)) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{milliseconds:03d}"

    def detect_turn_taking(
        self,
        segments: List[Dict],
        pause_threshold: float = 1.0
    ) -> List[Dict]:
        """
        Detect turn-taking by identifying pauses between segments.

        Args:
            segments: List of segment dictionaries from Whisper
            pause_threshold: Minimum pause duration (seconds) to indicate turn-taking

        Returns:
            List of segments with turn-taking markers
        """
        enhanced_segments = []

        for i, segment in enumerate(segments):
            turn_info = {
                'id': segment['id'],
                'start': segment['start'],
                'end': segment['end'],
                'text': segment['text'].strip(),
                'is_new_turn': False,
                'pause_before': 0.0
            }

            # Check if this is a new turn based on pause duration
            if i > 0:
                previous_end = segments[i - 1]['end']
                current_start = segment['start']
                pause_duration = current_start - previous_end

                if pause_duration >= pause_threshold:
                    turn_info['is_new_turn'] = True
                    turn_info['pause_before'] = pause_duration
            else:
                # First segment is always a new turn
                turn_info['is_new_turn'] = True

            enhanced_segments.append(turn_info)

        return enhanced_segments

    def transcribe_audio(
        self,
        audio_file: str,
        language: Optional[str] = None,
        pause_threshold: float = 1.0
    ) -> Dict:
        """
        Transcribe audio file with timestamp and turn-taking detection.

        Args:
            audio_file: Path to audio file
            language: Language code (e.g., 'en', 'es'). Auto-detects if None.
            pause_threshold: Minimum pause duration for turn-taking detection

        Returns:
            Dictionary containing transcription results
        """
        print(f"Transcribing audio file: {audio_file}")

        # Transcribe with word-level timestamps
        result = self.model.transcribe(
            audio_file,
            language=language,
            verbose=False,
            word_timestamps=True
        )

        # Detect turn-taking
        segments = self.detect_turn_taking(
            result['segments'],
            pause_threshold=pause_threshold
        )

        return {
            'audio_file': audio_file,
            'language': result['language'],
            'duration': result['segments'][-1]['end'] if result['segments'] else 0,
            'segments': segments,
            'full_text': result['text'].strip()
        }

    def save_to_text(
        self,
        transcription: Dict,
        output_file: str,
        include_pauses: bool = True
    ):
        """
        Save transcription to a formatted text file.

        Args:
            transcription: Transcription result dictionary
            output_file: Output file path
            include_pauses: Whether to include pause duration information
        """
        with open(output_file, 'w', encoding='utf-8') as f:
            # Write header
            f.write("=" * 80 + "\n")
            f.write("AUDIO TRANSCRIPTION WITH TIMESTAMPS\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Audio File: {transcription['audio_file']}\n")
            f.write(f"Language: {transcription['language']}\n")
            f.write(f"Duration: {self.format_timestamp(transcription['duration'])}\n")
            f.write(f"Total Segments: {len(transcription['segments'])}\n")
            f.write("\n" + "=" * 80 + "\n\n")

            # Write segments with timestamps
            turn_number = 1
            for segment in transcription['segments']:
                # Mark new turns
                if segment['is_new_turn']:
                    if segment['id'] > 0:  # Not the first segment
                        f.write("\n" + "-" * 80 + "\n")
                        if include_pauses and segment['pause_before'] > 0:
                            f.write(f"[Pause: {segment['pause_before']:.2f}s]\n")
                        f.write("-" * 80 + "\n\n")

                    f.write(f"Turn {turn_number}:\n")
                    turn_number += 1

                # Write timestamp and text
                start_time = self.format_timestamp(segment['start'])
                end_time = self.format_timestamp(segment['end'])
                f.write(f"[{start_time} --> {end_time}]\n")
                f.write(f"{segment['text']}\n\n")

            # Write full transcript
            f.write("\n" + "=" * 80 + "\n")
            f.write("FULL TRANSCRIPT (without timestamps)\n")
            f.write("=" * 80 + "\n\n")
            f.write(transcription['full_text'])
            f.write("\n")

        print(f"Transcription saved to: {output_file}")

    def save_to_json(self, transcription: Dict, output_file: str):
        """
        Save transcription to JSON format for programmatic use.

        Args:
            transcription: Transcription result dictionary
            output_file: Output JSON file path
        """
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(transcription, f, indent=2, ensure_ascii=False)

        print(f"JSON data saved to: {output_file}")


def main():
    """Main entry point for the audio transcriber."""
    parser = argparse.ArgumentParser(
        description="Transcribe audio files with turn-taking timestamps",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic transcription
  python audio_transcriber.py input.wav

  # Specify output file
  python audio_transcriber.py input.mp3 -o transcript.txt

  # Use larger model for better accuracy
  python audio_transcriber.py interview.m4a -m medium

  # Adjust pause threshold for turn detection
  python audio_transcriber.py conversation.wav -p 2.0

  # Specify language (skip auto-detection)
  python audio_transcriber.py audio.mp3 -l en

  # Save JSON output
  python audio_transcriber.py audio.wav --json output.json
        """
    )

    parser.add_argument(
        'audio_file',
        help='Path to the audio file to transcribe'
    )

    parser.add_argument(
        '-o', '--output',
        help='Output text file path (default: <audio_file>.txt)',
        default=None
    )

    parser.add_argument(
        '-m', '--model',
        choices=['tiny', 'base', 'small', 'medium', 'large'],
        default='base',
        help='Whisper model size (default: base). Larger = more accurate but slower'
    )

    parser.add_argument(
        '-l', '--language',
        help='Language code (e.g., en, es, fr). Auto-detects if not specified',
        default=None
    )

    parser.add_argument(
        '-p', '--pause-threshold',
        type=float,
        default=1.0,
        help='Minimum pause duration (seconds) to detect turn-taking (default: 1.0)'
    )

    parser.add_argument(
        '--no-pauses',
        action='store_true',
        help='Do not include pause duration information in output'
    )

    parser.add_argument(
        '--json',
        help='Also save results as JSON to specified file',
        default=None
    )

    parser.add_argument(
        '--device',
        choices=['cpu', 'cuda'],
        help='Device to run on (default: auto-detect)',
        default=None
    )

    args = parser.parse_args()

    # Check if audio file exists
    audio_path = Path(args.audio_file)
    if not audio_path.exists():
        print(f"Error: Audio file not found: {args.audio_file}")
        sys.exit(1)

    # Set output file path
    if args.output is None:
        output_file = audio_path.with_suffix('.txt')
    else:
        output_file = Path(args.output)

    try:
        # Initialize transcriber
        transcriber = AudioTranscriber(
            model_size=args.model,
            device=args.device
        )

        # Transcribe audio
        result = transcriber.transcribe_audio(
            audio_file=str(audio_path),
            language=args.language,
            pause_threshold=args.pause_threshold
        )

        # Save to text file
        transcriber.save_to_text(
            transcription=result,
            output_file=str(output_file),
            include_pauses=not args.no_pauses
        )

        # Save to JSON if requested
        if args.json:
            transcriber.save_to_json(result, args.json)

        print("\nTranscription completed successfully!")
        print(f"Detected language: {result['language']}")
        print(f"Total duration: {transcriber.format_timestamp(result['duration'])}")
        print(f"Number of turn-taking segments: {sum(1 for s in result['segments'] if s['is_new_turn'])}")

    except Exception as e:
        print(f"Error during transcription: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
