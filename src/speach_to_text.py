import csv
import re

import pandas as pd
import whisper
from moviepy import VideoFileClip
from PIL import Image


# Extract audio from MKV file
def extract_audio(video_path, audio_output_path):
    """
    Extract the audio track from a video file and save it to a specified path.

    :param video_path: Path to the input video file.
    :type video_path: str
    :param audio_output_path: Path where the extracted audio file will be saved.
    :type audio_output_path: str
    :author: Neil Ross Daniel Manohar

    **Usage:**

    Extract audio from a video file in MKV format and save it as an MP3 or WAV file.

    **Example:**

    .. code-block:: python

        extract_audio("./data/video.mkv", "./data/audio.mp3")

    **Details:**

    - The function uses `moviepy.editor.VideoFileClip` to load the video file.
    - Extracts the audio component of the video and writes it to the specified output path.
    """
    video = VideoFileClip(video_path)
    video.audio.write_audiofile(audio_output_path)
    print(f"Audio extracted to: {audio_output_path}")


# Transcribe audio to CSV with video timestamps
def transcribe_audio_to_csv_with_video_time(audio_file_path, output_csv_path):
    """
    Transcribe an audio file and save the results to a CSV file, including video timestamps.

    :param audio_file_path: Path to the input audio file.
    :type audio_file_path: str
    :param output_csv_path: Path where the transcription will be saved as a CSV file.
    :type output_csv_path: str
    :author: Neil Ross Daniel Manohar

    **Usage:**

    Transcribe speech from an audio file and save text, start and end times, and average video time to a CSV.

    **Example:**

    .. code-block:: python

        transcribe_audio_to_csv_with_video_time("./data/audio.mp3", "./data/transcription.csv")

    **Details:**

    - Uses the Whisper model for speech-to-text transcription.
    - Includes word timestamps in the transcription.
    - Calculates video time as the midpoint of start and end times for each segment.
    """
    model = whisper.load_model("base")
    result = model.transcribe(audio_file_path, word_timestamps=True)

    segments = [
        {
            "start": segment["start"],
            "end": segment["end"],
            "text": segment["text"],
            "video_time": (segment["start"] + segment["end"]) / 2,
        }
        for segment in result["segments"]
    ]

    with open(
        output_csv_path, mode="w", newline="", encoding="utf-8"
    ) as csv_file:
        writer = csv.DictWriter(
            csv_file, fieldnames=["start", "end", "text", "video_time"]
        )
        writer.writeheader()
        writer.writerows(segments)

    print(f"Transcription saved to: {output_csv_path}")


# Annotate transcription using dictionaries
def annotate_transcription(transcription, dictionaries):
    """
    Annotate a transcription dataset using one or more dictionaries for term replacement.

    :param transcription: DataFrame containing transcription data.
    :type transcription: pandas.DataFrame
    :param dictionaries: List of DataFrames containing term and slang mappings.
    :type dictionaries: list[pandas.DataFrame]
    :return: Updated transcription DataFrame with annotated terms.
    :rtype: pandas.DataFrame
    :author: Neil Ross Daniel Manohar

    **Usage:**

    Update transcription text by replacing terms with their official forms from dictionaries.

    **Example:**

    .. code-block:: python

        updated_transcription = annotate_transcription(transcription, dictionaries)

    **Details:**

    - Each dictionary DataFrame is expected to have columns named 'Term' and 'SlangX' (e.g., Slang1, Slang2).
    - The function searches for slang terms in the transcription text and replaces them with their corresponding terms.
    - Preserves original text where no match is found.
    """
    transcription_updated = transcription.copy()

    for dictionary in dictionaries:
        for _, row in dictionary.iterrows():
            term_columns = ["Term"] + [
                col
                for col in dictionary.columns
                if col.startswith("Slang") and col in dictionary
            ]
            terms = [row[col] for col in term_columns if pd.notna(row[col])]
            terms = [term.lower() for term in terms if isinstance(term, str)]

            for term in terms:
                transcription_updated["text"] = transcription_updated[
                    "text"
                ].str.replace(
                    r"\b" + re.escape(term) + r"\b",
                    row["Term"],
                    case=False,
                    regex=True,
                )
    return transcription_updated


# Take screenshots of the video at specified times
def take_screenshots_at_video_times(video_path, transcription, output_dir):
    """
    Capture screenshots at specific video times and save them as PNG files.

    :param video_path: Path to the input video file.
    :type video_path: str
    :param transcription: DataFrame containing transcription data including 'video_time' for screenshots.
    :type transcription: pandas.DataFrame
    :param output_dir: Directory where screenshots will be saved.
    :type output_dir: str
    :author: Neil Ross Daniel Manohar

    **Usage:**

    Take screenshots at each 'video_time' in the transcription data and save them.

    **Example:**

    .. code-block:: python

        take_screenshots_at_video_times("./data/video.mkv", transcription, "./data/screenshots/")

    **Details:**

    - Captures screenshots at times specified in the 'video_time' column.
    - Saves screenshots as PNG files named with the video recording name and video time (e.g., 'video_0.32.png').
    - Uses the `moviepy.editor.VideoFileClip` to load the video and save the frames.
    """
    video = VideoFileClip(video_path)

    for idx, row in transcription.iterrows():
        time = row["video_time"]
        screenshot_path = f"{output_dir}/{video_path.split('/')[-1].split('.')[0]}_{time:.2f}.png"

        # Grab the frame at the specific video time
        frame = video.get_frame(time)

        # Convert the frame (numpy array) to a PIL Image
        image = Image.fromarray(frame)

        # Save the image
        image.save(screenshot_path)
        print(f"Screenshot saved: {screenshot_path}")


# Main process
if __name__ == "__main__":
    # File paths
    video_path = "./data/2024-10-07 19-22-09.mkv"
    audio_path = "./data/2024-10-07 19-22-09_audio.mp3"
    transcription_path = "./data/transcription_with_video_time.csv"
    updated_transcription_path = "./data/updated_transcription.csv"
    screenshot_dir = "./data/screenshots"

    # Create screenshot directory if not exists
    import os

    if not os.path.exists(screenshot_dir):
        os.makedirs(screenshot_dir)

    # Load dictionaries
    valorant_dict = pd.read_csv("./data/Dictionary(Valo).csv")
    valorant_dict = valorant_dict.drop(valorant_dict.columns[8:], axis=1)
    league_dict = pd.read_csv("./data/Dictionary(League).csv")
    dictionaries = [valorant_dict, league_dict]

    # Extract audio
    extract_audio(video_path, audio_path)

    # Transcribe audio
    transcribe_audio_to_csv_with_video_time(audio_path, transcription_path)

    # Annotate transcription
    transcription = pd.read_csv(transcription_path)
    updated_transcription = annotate_transcription(transcription, dictionaries)

    # Save updated transcription
    updated_transcription.to_csv(
        updated_transcription_path, index=False, encoding="utf-8"
    )
    print(f"Updated transcription saved to: {updated_transcription_path}")

    # Take screenshots at video times
    take_screenshots_at_video_times(
        video_path, updated_transcription, screenshot_dir
    )
