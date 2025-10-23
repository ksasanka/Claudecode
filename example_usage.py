#!/usr/bin/env python3
"""
Example usage of the AudioTranscriber class for programmatic access.

This demonstrates how to use the transcriber in your own Python scripts.
"""

from audio_transcriber import AudioTranscriber


def example_basic_usage():
    """Basic transcription example."""
    print("Example 1: Basic Transcription")
    print("-" * 50)

    # Initialize transcriber with base model
    transcriber = AudioTranscriber(model_size='base')

    # Transcribe an audio file
    result = transcriber.transcribe_audio(
        audio_file='example_audio.mp3',
        pause_threshold=1.0
    )

    # Save to text file
    transcriber.save_to_text(result, 'transcript.txt')

    print(f"Language detected: {result['language']}")
    print(f"Duration: {transcriber.format_timestamp(result['duration'])}")
    print(f"Number of segments: {len(result['segments'])}\n")


def example_advanced_usage():
    """Advanced usage with custom settings."""
    print("Example 2: Advanced Usage with JSON Output")
    print("-" * 50)

    # Initialize with larger model for better accuracy
    transcriber = AudioTranscriber(model_size='small')

    # Transcribe with custom pause threshold and language
    result = transcriber.transcribe_audio(
        audio_file='interview.wav',
        language='en',  # Specify language to skip auto-detection
        pause_threshold=2.0  # 2 second threshold for formal interviews
    )

    # Save both text and JSON formats
    transcriber.save_to_text(result, 'interview_transcript.txt')
    transcriber.save_to_json(result, 'interview_data.json')

    print(f"Transcription complete!")
    print(f"Total speaking turns: {sum(1 for s in result['segments'] if s['is_new_turn'])}\n")


def example_segment_analysis():
    """Example of analyzing transcription segments."""
    print("Example 3: Analyzing Segments")
    print("-" * 50)

    transcriber = AudioTranscriber(model_size='base')

    result = transcriber.transcribe_audio(
        audio_file='conversation.m4a',
        pause_threshold=1.0
    )

    # Analyze segments
    total_turns = 0
    total_pause_time = 0
    longest_segment = None
    max_duration = 0

    for segment in result['segments']:
        # Count turns
        if segment['is_new_turn']:
            total_turns += 1

        # Sum pause durations
        total_pause_time += segment['pause_before']

        # Find longest segment
        duration = segment['end'] - segment['start']
        if duration > max_duration:
            max_duration = duration
            longest_segment = segment

    print(f"Total speaking turns: {total_turns}")
    print(f"Total pause time: {total_pause_time:.2f} seconds")
    print(f"Average pause per turn: {total_pause_time/max(total_turns, 1):.2f} seconds")
    print(f"Longest continuous speech: {max_duration:.2f} seconds")
    if longest_segment:
        print(f"Longest segment text: {longest_segment['text'][:100]}...\n")


def example_turn_extraction():
    """Example of extracting text by turns."""
    print("Example 4: Extracting Speaking Turns")
    print("-" * 50)

    transcriber = AudioTranscriber(model_size='base')

    result = transcriber.transcribe_audio(
        audio_file='meeting.mp3',
        pause_threshold=1.5
    )

    # Group segments by turn
    turns = []
    current_turn = []

    for segment in result['segments']:
        if segment['is_new_turn'] and current_turn:
            # Save previous turn
            turns.append({
                'start': current_turn[0]['start'],
                'end': current_turn[-1]['end'],
                'text': ' '.join(s['text'] for s in current_turn)
            })
            current_turn = []

        current_turn.append(segment)

    # Don't forget the last turn
    if current_turn:
        turns.append({
            'start': current_turn[0]['start'],
            'end': current_turn[-1]['end'],
            'text': ' '.join(s['text'] for s in current_turn)
        })

    # Print turns
    for i, turn in enumerate(turns, 1):
        start_time = transcriber.format_timestamp(turn['start'])
        end_time = transcriber.format_timestamp(turn['end'])
        print(f"\nTurn {i} [{start_time} - {end_time}]:")
        print(f"  {turn['text'][:150]}...")


def example_real_time_callback():
    """Example showing how to process segments as they're generated."""
    print("Example 5: Processing Segments with Custom Logic")
    print("-" * 50)

    transcriber = AudioTranscriber(model_size='base')

    result = transcriber.transcribe_audio(
        audio_file='presentation.wav',
        pause_threshold=1.0
    )

    # Custom processing: Find segments with questions
    question_words = ['what', 'when', 'where', 'who', 'why', 'how', 'can', 'could', 'would']

    questions = []
    for segment in result['segments']:
        text_lower = segment['text'].lower()
        # Check if segment contains question words or ends with '?'
        if any(word in text_lower for word in question_words) or '?' in segment['text']:
            questions.append({
                'time': transcriber.format_timestamp(segment['start']),
                'text': segment['text']
            })

    print(f"\nFound {len(questions)} potential questions:")
    for q in questions[:5]:  # Show first 5
        print(f"  [{q['time']}] {q['text']}")


if __name__ == '__main__':
    print("=" * 50)
    print("Audio Transcriber - Example Usage")
    print("=" * 50)
    print()

    # Note: These examples assume you have audio files available
    # Replace the filenames with your actual audio files

    print("These examples demonstrate various ways to use the AudioTranscriber.")
    print("Make sure to replace the audio file paths with your actual files.\n")

    # Uncomment the examples you want to run:

    # example_basic_usage()
    # example_advanced_usage()
    # example_segment_analysis()
    # example_turn_extraction()
    # example_real_time_callback()

    print("\nTo run an example, uncomment it in the __main__ section.")
    print("For command-line usage, use: python audio_transcriber.py <audio_file>")
