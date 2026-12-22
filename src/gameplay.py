import cv2
import numpy as np
import pandas as pd
from moviepy import VideoFileClip


def interpolate_gaze_data(gaze_data, total_frames, fps):
    """
    Interpolate gaze data to match the number of video frames.

    :param gaze_data: pd.DataFrame
        DataFrame containing gaze_x, gaze_y, and frame_index.
    :param total_frames: int
        Total number of frames in the video.
    :param fps: int
        Frames per second of the video.
    :return: pd.DataFrame
        Interpolated DataFrame with gaze_x and gaze_y for each frame.

    Author: Neil Ross Daniel
    """
    frame_indices = np.arange(0, total_frames)

    # Interpolate gaze data for each frame
    gaze_x_interp = np.interp(
        frame_indices, gaze_data["frame_index"], gaze_data["gaze_x"]
    )
    gaze_y_interp = np.interp(
        frame_indices, gaze_data["frame_index"], gaze_data["gaze_y"]
    )

    # Create a DataFrame for interpolated gaze data
    interpolated_gaze = pd.DataFrame(
        {
            "frame_index": frame_indices,
            "gaze_x": gaze_x_interp,
            "gaze_y": gaze_y_interp,
        }
    )

    return interpolated_gaze


def process_frame(frame, frame_idx, interpolated_gaze):
    """
    Process each frame, adding interpolated gaze data as circles on the frame.

    :param frame: np.ndarray
        The current frame of the video.
    :param frame_idx: int
        The index of the current frame.
    :param interpolated_gaze: pd.DataFrame
        DataFrame with interpolated gaze data.
    :return: np.ndarray
        Frame with gaze points drawn on it.

    Author: Neil Ross Daniel
    """
    writable_frame = frame.copy()

    if frame_idx >= len(interpolated_gaze):
        return writable_frame

    # Get interpolated gaze coordinates for the current frame
    gaze_x, gaze_y = interpolated_gaze.loc[frame_idx, ["gaze_x", "gaze_y"]]

    # Convert gaze coordinates to pixel values
    frame_height, frame_width = writable_frame.shape[0:2]
    gaze_pixel_x = int(gaze_x * frame_width)
    gaze_pixel_y = int(gaze_y * frame_height)

    # Draw a circle at the interpolated gaze point on the frame
    cv2.circle(
        writable_frame,
        (gaze_pixel_x, gaze_pixel_y),
        radius=45,
        color=(0, 255, 0),
        thickness=2,
    )

    return writable_frame


def add_gaze_to_video(video_path, output_path, gaze_data_filtered, fps=30):
    """
    Add interpolated gaze data as overlays to a video.

    :param video_path: str
        Path to the input video file.
    :param output_path: str
        Path to save the output video file with gaze overlays.
    :param gaze_data_filtered: pd.DataFrame
        Filtered DataFrame containing gaze data.
    :param fps: int
        Frames per second of the video.
    """
    clip = VideoFileClip(video_path).set_fps(fps)
    total_frames = int(clip.duration * fps)

    interpolated_gaze = interpolate_gaze_data(
        gaze_data_filtered, total_frames, fps
    )

    processed_clip = clip.fl_image(
        lambda frame: process_frame(
            frame, int(clip.reader.pos), interpolated_gaze
        )
    )

    processed_clip.write_videofile(
        output_path, fps=fps, codec="libx264", audio_codec="aac"
    )


if __name__ == "__main__":
    # Paths and parameters
    video_path = "./Data/Session/data_07-10-2024/2024-10-07 18-34-21.mkv"
    output_path = (
        "./Data/Session/data_07-10-2024/gameplay_with_gaze_interpolated_2.mp4"
    )
    fps = 30

    # Load and preprocess the gaze data
    merged_session = pd.read_csv(
        "./Data/Session/data_07-10-2024/P005_valorant_2024-10-07_19-12-32.csv"
    )
    session_2 = pd.read_csv(
        "./Data/Session/data_07-10-2024/P005_valorant_2024-10-07_20-06-28.csv"
    )
    merged_session = pd.concat([merged_session, session_2], ignore_index=True)

    gaze_data_filtered = merged_session[
        (merged_session["gaze_x"].notnull())
        & (merged_session["gaze_y"].notnull())
    ]
    gaze_data_filtered["unix_time"] = pd.to_numeric(
        gaze_data_filtered["unix_time"], errors="coerce"
    )
    gaze_data_filtered = gaze_data_filtered.dropna(subset=["unix_time"])

    gaze_data_filtered["frame_index"] = (
        (
            gaze_data_filtered["unix_time"]
            - gaze_data_filtered["unix_time"].min()
        )
        * fps
    ).astype(int)
    gaze_data_filtered["timestamp"] = pd.to_datetime(
        gaze_data_filtered["timestamp"], errors="coerce"
    )
    gaze_data_filtered = gaze_data_filtered.dropna(subset=["timestamp"])

    # Add gaze data to the video
    add_gaze_to_video(video_path, output_path, gaze_data_filtered, fps)
