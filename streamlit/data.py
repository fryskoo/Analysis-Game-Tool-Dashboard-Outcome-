import csv
import os
import re
import zipfile

import cv2
import numpy as np
import pandas as pd
import whisper
from moviepy import ImageSequenceClip, VideoFileClip
from PIL import Image
from pydub import AudioSegment  # For audio conversion if necessary

import streamlit as st


# Function to extract audio from a video file
def extract_audio(video_path, audio_output_path):
    """
    Extracts audio from a video file and saves it to the specified path.

    Parameters:
        video_path (str): Path to the input video file.
        audio_output_path (str): Path to save the extracted audio file.

    Returns:
        str: Path to the extracted audio file.

    Raises:
        Exception: If the audio extraction process fails.
    """

    try:
        video = VideoFileClip(video_path)
        video.audio.write_audiofile(audio_output_path)
        return audio_output_path
    except Exception as e:
        raise Exception(f"Failed to extract audio from video: {e}")


# Function to transcribe audio with video timestamps
def transcribe_audio_to_csv_with_video_time(audio_file_path, output_csv_path):
    """
    Transcribes audio using Whisper and generates a CSV with timestamps and text.

    Parameters:
        audio_file_path (str): Path to the input audio file.
        output_csv_path (str): Path to save the transcription CSV.

    Returns:
        str: Path to the transcription CSV file.

    Raises:
        Exception: If the transcription process fails.
    """

    try:
        # Convert audio to WAV if it's in MP3 format to avoid format issues
        if audio_file_path.endswith(".mp3"):
            audio = AudioSegment.from_mp3(audio_file_path)
            wav_path = audio_file_path.replace(".mp3", ".wav")
            audio.export(wav_path, format="wav")
            audio_file_path = wav_path  # Update to the WAV file

        model = whisper.load_model("base")  # Load Whisper model
        result = model.transcribe(audio_file_path, word_timestamps=True)

        if not result:
            raise ValueError(
                f"Failed to transcribe audio from: {audio_file_path}"
            )

        segments = [
            {
                "start": segment["start"],
                "end": segment["end"],
                "text": segment["text"],
                "video_time": (segment["start"] + segment["end"])
                / 2,  # Calculate midpoint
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

        return output_csv_path
    except Exception as e:
        raise Exception(f"Failed to transcribe audio: {e}")


# Function to take screenshots from the video at specific times
def take_screenshots_at_video_times(
    video_path, transcription_csv, output_dir=".data/screenshots"
):
    """
    Captures screenshots from a video based on timestamps from a transcription CSV.

    Parameters:
        video_path (str): Path to the video file.
        transcription_csv (str): Path to the CSV containing transcription data with timestamps.
        output_dir (str): Directory to save the screenshots.

    Returns:
        list: List of file paths to the saved screenshots.

    Raises:
        Exception: If an error occurs during processing.
    """
    os.makedirs(output_dir, exist_ok=True)
    video_name = os.path.splitext(os.path.basename(video_path))[0]
    video = VideoFileClip(video_path)
    transcription = pd.read_csv(transcription_csv)

    screenshots = []
    for index, row in transcription.iterrows():
        video_time = row["video_time"]
        frame = video.get_frame(video_time)
        screenshot_path = os.path.join(
            output_dir, f"{video_name}_{video_time:.2f}.png"
        )
        screenshot_image = Image.fromarray(frame)
        screenshot_image.save(screenshot_path)
        screenshots.append(screenshot_path)
    return screenshots


# Function to preprocess gaze data
# Function to preprocess gaze data and add frame_index
def preprocess_gaze_data(data, video_fps):
    """
    Preprocesses gaze data by interpolating missing values and adding frame indices.

    Parameters:
        data (pd.DataFrame): DataFrame containing gaze data with columns like 'screen_resolution', 'gaze_x', 'gaze_y'.
        video_fps (float): Frames per second of the video.

    Returns:
        pd.DataFrame: Processed DataFrame with interpolated gaze points and calculated frame indices.

    Raises:
        KeyError: If the 'unix_time' column is missing.
    """

    resolution_split = data["screen_resolution"].str.split("x", expand=True)
    data["screen_width"] = resolution_split[0].astype(int)
    data["screen_height"] = resolution_split[1].astype(int)

    # Interpolate missing gaze data
    data["left_gaze_x"] = data["left_gaze_x"].interpolate()
    data["left_gaze_y"] = data["left_gaze_y"].interpolate()
    data["right_gaze_x"] = data["right_gaze_x"].interpolate()
    data["right_gaze_y"] = data["right_gaze_y"].interpolate()

    # Calculate average gaze points
    data["gaze_x"] = data[["left_gaze_x", "right_gaze_x"]].mean(axis=1)
    data["gaze_y"] = data[["left_gaze_y", "right_gaze_y"]].mean(axis=1)

    # Drop rows where gaze_x or gaze_y is still NaN
    data = data.dropna(subset=["gaze_x", "gaze_y"]).reset_index(drop=True)

    # Calculate frame_index using unix_time and video_fps
    if "unix_time" not in data.columns:
        raise KeyError("'unix_time' column missing in the gaze data file")
    start_time = data["unix_time"].iloc[0]
    data["frame_index"] = (
        (data["unix_time"] - start_time) / (1 / video_fps)
    ).astype(int)

    return data


# Function to interpolate gaze data
def interpolate_gaze_data(gaze_data, total_frames, fps):
    """
    Interpolates gaze data to match video frame indices.

    Parameters:
        gaze_data (pd.DataFrame): Gaze data with frame_index, gaze_x, and gaze_y columns.
        total_frames (int): Total number of frames in the video.
        fps (int): Frames per second of the video.

    Returns:
        pd.DataFrame: DataFrame with interpolated gaze points for every video frame.
    """
    frame_indices = np.arange(0, total_frames)

    # Interpolate gaze data
    gaze_x_interp = np.interp(
        frame_indices, gaze_data["frame_index"], gaze_data["gaze_x"]
    )
    gaze_y_interp = np.interp(
        frame_indices, gaze_data["frame_index"], gaze_data["gaze_y"]
    )

    return pd.DataFrame(
        {
            "frame_index": frame_indices,
            "gaze_x": gaze_x_interp,
            "gaze_y": gaze_y_interp,
        }
    )


# Function to process frames and add gaze
def process_frame(frame, frame_idx, interpolated_gaze):
    """
    Draws a gaze point circle on a given video frame.

    Parameters:
        frame (np.ndarray): Video frame in numpy array format.
        frame_idx (int): Current frame index.
        interpolated_gaze (pd.DataFrame): DataFrame with interpolated gaze data.

    Returns:
        np.ndarray: Frame with gaze point drawn.
    """
    writable_frame = frame.copy()
    if frame_idx >= len(interpolated_gaze):
        return writable_frame
    gaze_x, gaze_y = interpolated_gaze.loc[frame_idx, ["gaze_x", "gaze_y"]]
    frame_height, frame_width = writable_frame.shape[0:2]
    gaze_pixel_x = int(gaze_x * frame_width)
    gaze_pixel_y = int(gaze_y * frame_height)
    cv2.circle(
        writable_frame,
        (gaze_pixel_x, gaze_pixel_y),
        radius=15,
        color=(0, 255, 0),
        thickness=3,
    )
    return writable_frame


# Function to overlay gaze on video
def add_gaze_to_video(video_path, output_path, gaze_data, fps=30):
    """
    Overlays gaze points on video frames and saves a new video.

    Parameters:
        video_path (str): Path to the input video file.
        output_path (str): Path to save the output video.
        gaze_data (pd.DataFrame): Processed gaze data with interpolated gaze points.
        fps (int): Frames per second of the output video.

    Returns:
        None
    """
    clip = VideoFileClip(video_path)
    total_frames = int(clip.duration * fps)
    interpolated_gaze = interpolate_gaze_data(gaze_data, total_frames, fps)
    processed_frames = [
        process_frame(frame, i, interpolated_gaze)
        for i, frame in enumerate(clip.iter_frames(fps=fps, dtype="uint8"))
    ]
    processed_clip = ImageSequenceClip(processed_frames, fps=fps)
    processed_clip.write_videofile(
        output_path, fps=fps, codec="libx264", audio_codec="aac"
    )


# Helper Function: Create a ZIP file from a directory
def create_zip_from_dir(zip_file_path, dir_path):
    """
    Compresses the contents of a directory into a ZIP file.

    Parameters:
        zip_file_path (str): Path for the created ZIP file.
        dir_path (str): Path to the directory to compress.

    Returns:
        str: Path to the created ZIP file.
    """
    with zipfile.ZipFile(zip_file_path, "w") as zipf:
        for root, dirs, files in os.walk(dir_path):
            for file in files:
                file_path = os.path.join(root, file)
                zipf.write(file_path, os.path.relpath(file_path, dir_path))
    return zip_file_path


def render():
    st.title("Video and Gaze Preprocessing Tool")

    st.markdown(
        """
    ### Functionalities:
    - Extract **audio** from a video.
    - Transcribe audio and generate a **CSV** with timestamps and text.
    - Capture **screenshots** at specific timestamps and download them as a ZIP file.
    - Download the **transcription** file in CSV format.
    """
    )

    # Video Upload
    video_file = st.file_uploader(
        "Upload a video file:", type=["mp4", "mkv", "avi"]
    )

    if video_file:
        st.info("Processing uploaded video. Please wait...")
        # Save uploaded video temporarily
        temp_dir = "temp"
        os.makedirs(temp_dir, exist_ok=True)
        video_path = os.path.join(temp_dir, video_file.name)
        with open(video_path, "wb") as f:
            f.write(video_file.getbuffer())

        # Paths for output
        audio_output_path = os.path.join(temp_dir, "extracted_audio.mp3")
        transcription_csv_path = os.path.join(temp_dir, "transcription.csv")
        screenshots_dir = os.path.join(temp_dir, "screenshots")
        zip_file_path = os.path.join(temp_dir, "screenshots.zip")

        try:
            # Extract Audio
            extract_audio(video_path, audio_output_path)
            st.success("Audio extracted successfully.")

            # Transcribe Audio
            transcribe_audio_to_csv_with_video_time(
                audio_output_path, transcription_csv_path
            )
            st.success("Audio transcription completed.")
            transcription = pd.read_csv(transcription_csv_path)
            st.write("### Transcription Preview")
            st.dataframe(transcription.head())
            st.write(f"Transcription file saved to: {transcription_csv_path}")

            # Download Transcription as CSV
            with open(transcription_csv_path, "rb") as trans_csv:
                st.download_button(
                    label="Download Transcription CSV",
                    data=trans_csv,
                    file_name="transcription.csv",
                    mime="text/csv",
                )

            # Capture Screenshots
            st.info("Capturing screenshots from the video...")
            screenshots = take_screenshots_at_video_times(
                video_path, transcription_csv_path, screenshots_dir
            )
            st.success(f"Captured {len(screenshots)} screenshots.")

            # Create ZIP File for Screenshots
            zip_path = create_zip_from_dir(zip_file_path, screenshots_dir)

            # Offer the ZIP File for Download
            with open(zip_path, "rb") as zip_f:
                st.download_button(
                    label="Download Screenshots as ZIP",
                    data=zip_f,
                    file_name="screenshots.zip",
                    mime="application/zip",
                )

        except Exception as e:
            st.error(f"An error occurred: {e}")

    else:
        st.warning("Please upload a video file to get started.")

    st.write("### Gameplay Preprocessing")
    st.info(
        "Upload the gameplay video and gaze data to overlay gaze points on the video."
    )

    gaze_file = st.file_uploader("Upload gaze data file (CSV):", type=["csv"])
    video_file = st.file_uploader(
        "Upload video file for gameplay preprocessing (e.g., .mp4, .avi):",
        type=["mp4", "mkv", "avi"],
    )

    if gaze_file and video_file:
        gaze_data = pd.read_csv(gaze_file)

        video_path = os.path.join("temp", video_file.name)
        os.makedirs("temp", exist_ok=True)
        with open(video_path, "wb") as f:
            f.write(video_file.getbuffer())

        try:
            # Load video and calculate fps
            video = VideoFileClip(video_path)
            video_fps = video.fps
            total_frames = int(video.duration * video_fps)

            # Preprocess gaze data
            gaze_data_processed = preprocess_gaze_data(gaze_data, video_fps)

            # Overlay gaze on video
            output_path = os.path.join("temp", "video_with_gaze.mp4")
            add_gaze_to_video(
                video_path, output_path, gaze_data_processed, fps=video_fps
            )
            st.success(
                f"Gaze overlay added to video successfully! Saved to {output_path}"
            )

            # Display processed video
            st.video(output_path)
            with open(output_path, "rb") as f:
                st.download_button(
                    label="Download Video with Gaze Overlay",
                    data=f,
                    file_name="video_with_gaze.mp4",
                    mime="video/mp4",
                )

        except Exception as e:
            st.error(f"An error occurred: {e}")


if __name__ == "__main__":
    render()
