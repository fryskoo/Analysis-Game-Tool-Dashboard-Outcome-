import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sqlalchemy import create_engine

import streamlit as st


def render():
    # Add page description using Markdown
    st.markdown(
        """
    ## Graphs and Video Analysis

    This page allows you to:
    1. **Play Gameplay Videos** with gaze overlays.
    2. **Visualize Datasets** from preprocessed logs, including:
       - Gaze data (heatmaps).
       - Input log data (mouse trajectories and event distributions).
       - Webcam data (emotion distribution and pie charts).
       - Physiological data, such as Heart Rate (HR), Blood Volume Pulse (BVP), and Temperature (TEMP).

    Customize your analysis by selecting datasets for visualization and viewing gameplay videos directly on the interface.
    """,
        unsafe_allow_html=True,
    )
    st.title("Graphs and Video Analysis")

    # Layout configuration: Split the page into two columns
    video_col, graph_col = st.columns(2)

    # Video Section
    with video_col:
        st.subheader("Gameplay Video Playback")
        video_path = "./data/2025-01-22_20-29-34_with_gaze_interpolated_3.mp4"
        st.video(video_path)

    # Graph Section
    with graph_col:
        st.subheader("Graphs from Preprocessed Data")

        # Database Connection
        db_url = "postgresql://postgres:postgres@194.171.191.226:2091/database_1"  # Update with your database credentials
        engine = create_engine(db_url)

        # Queries to fetch data for each dataset
        queries = {
            "Gaze Data": "SELECT * FROM gaze_data where session_id = 8;",
            "Input Log": "SELECT * FROM input_log where session_id = 8;",
            "Webcam Data": "SELECT * FROM webcam_data where session_id = 8;",
            "ACC": "SELECT * FROM acc where session_id = 8;",
            "BVP": "SELECT * FROM bvp where session_id = 8;",
            "EDA": "SELECT * FROM eda where session_id = 8;",
            "HR": "SELECT * FROM hr where session_id = 8;",
            "IBI": "SELECT * FROM ibi where session_id = 8;",
            "TEMP": "SELECT * FROM temp where session_id = 8;",
        }

        sns.set(style="whitegrid")

        def plot_gaze_data(data):
            st.subheader("Gaze Heatmaps")
            fig_left, ax_left = plt.subplots(figsize=(8, 6))
            sns.kdeplot(
                x=data["left_gaze_x"],
                y=data["left_gaze_y"],
                cmap="Reds",
                fill=True,
                ax=ax_left,
            )
            ax_left.set_title("Left Eye Gaze Heatmap")
            st.pyplot(fig_left)

            fig_right, ax_right = plt.subplots(figsize=(8, 6))
            sns.kdeplot(
                x=data["right_gaze_x"],
                y=data["right_gaze_y"],
                cmap="Blues",
                fill=True,
                ax=ax_right,
            )
            ax_right.set_title("Right Eye Gaze Heatmap")
            st.pyplot(fig_right)

        def plot_input_log(data):
            st.subheader("Input Log Visualizations")

            # Event Type Distribution
            event_counts = data["event_type"].value_counts()
            fig_event, ax_event = plt.subplots(figsize=(10, 6))
            event_counts.plot(kind="bar", ax=ax_event)
            ax_event.set_title("Event Type Distribution")
            ax_event.set_xlabel("Event Type")
            ax_event.set_ylabel("Frequency")
            st.pyplot(fig_event)

            # Mouse Trajectory
            coords = data["event_data"].str.extract(
                r"Position: \((\d+), (\d+)\)"
            )
            data["x"] = coords[0].astype(float)
            data["y"] = coords[1].astype(float)

            fig_traj, ax_traj = plt.subplots(figsize=(10, 6))
            ax_traj.plot(
                data["x"], data["y"], alpha=0.7, label="Mouse Trajectory"
            )
            ax_traj.set_title("Mouse Movement Trajectory")
            ax_traj.set_xlabel("X Position")
            ax_traj.set_ylabel("Y Position")
            ax_traj.legend()
            st.pyplot(fig_traj)

        def plot_webcam_data(data):
            st.subheader("Webcam Data Visualizations")

            # Emotion Distribution
            emotion_counts = data["emotion"].value_counts()
            fig_bar, ax_bar = plt.subplots(figsize=(10, 6))
            emotion_counts.plot(kind="bar", ax=ax_bar, color="skyblue")
            ax_bar.set_title("Emotion Distribution")
            ax_bar.set_xlabel("Emotion")
            ax_bar.set_ylabel("Frequency")
            st.pyplot(fig_bar)

            # Emotion Proportion Pie Chart
            fig_pie, ax_pie = plt.subplots(figsize=(8, 8))
            emotion_counts.plot(kind="pie", autopct="%1.1f%%", ax=ax_pie)
            ax_pie.set_title("Emotion Proportion")
            ax_pie.set_ylabel("")
            st.pyplot(fig_pie)

        def plot_acc(data):
            st.subheader("Accelerometer Data (X, Y, Z)")
            fig, ax = plt.subplots(figsize=(10, 6))
            for axis in ["x", "y", "z"]:
                ax.plot(data["datum"], data[axis], label=axis)
            ax.set_title("Accelerometer Data Over Time")
            ax.set_xlabel("Time")
            ax.set_ylabel("Acceleration")
            ax.legend()
            st.pyplot(fig)

        def plot_generic_line(data, column, title, ylabel, color):
            st.subheader(title)
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.plot(data["datum"], data[column], color=color, label=ylabel)
            ax.set_title(title)
            ax.set_xlabel("Time")
            ax.set_ylabel(ylabel)
            ax.legend()
            st.pyplot(fig)

        def plot_generic_scatter(data, column, title, ylabel, color):
            st.subheader(title)
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.scatter(data["datum"], data[column], color=color, label=ylabel)
            ax.set_title(title)
            ax.set_xlabel("Time")
            ax.set_ylabel(ylabel)
            ax.legend()
            st.pyplot(fig)

        # Dynamically display checkboxes for datasets
        selected_files = []
        for key in queries.keys():
            if st.checkbox(f"Visualize {key}", value=False):
                selected_files.append(key)

        # Visualization for selected files
        for key in selected_files:
            st.write(f"### {key} Dataset")
            try:
                data = pd.read_sql_query(queries[key], engine)

                # Apply pd.to_datetime for time_stamp where required
                if key in ["ACC", "BVP", "EDA", "HR", "IBI", "TEMP"]:
                    data["datum"] = pd.to_datetime(data["datum"])

                st.write("Sample of the Dataset:")
                st.write(data.head())

                if key == "Gaze Data":
                    plot_gaze_data(data)
                elif key == "Input Log":
                    plot_input_log(data)
                elif key == "Webcam Data":
                    plot_webcam_data(data)
                elif key == "ACC":
                    plot_acc(data)
                elif key == "BVP":
                    plot_generic_line(
                        data,
                        "bvp",
                        "Blood Volume Pulse Over Time",
                        "BVP",
                        "purple",
                    )
                elif key == "EDA":
                    plot_generic_line(
                        data,
                        "eda",
                        "Electrodermal Activity Over Time",
                        "EDA",
                        "green",
                    )
                elif key == "HR":
                    plot_generic_line(
                        data,
                        "hr",
                        "Heart Rate Over Time",
                        "Heart Rate (bpm)",
                        "red",
                    )
                elif key == "IBI":
                    plot_generic_scatter(
                        data,
                        "ibi_t",
                        "Inter-beat Interval Over Time",
                        "IBI (seconds)",
                        "orange",
                    )
                elif key == "TEMP":
                    plot_generic_line(
                        data,
                        "temp",
                        "Temperature Over Time",
                        "Temperature (°C)",
                        "blue",
                    )

            except Exception as e:
                st.error(f"Error loading {key} dataset: {e}")

            st.success("Selected visualizations rendered successfully.")


# def render():
#     # Add page description using Markdown
#     st.markdown("""
#     ## Graphs and Video Analysis

#     This page allows you to:
#     1. **Play Gameplay Videos** with gaze overlays.
#     2. **Visualize Datasets** from preprocessed logs, including:
#        - Gaze data (heatmaps).
#        - Input log data (mouse trajectories and event distributions).
#        - Webcam data (emotion distribution and pie charts).
#        - Physiological data, such as Heart Rate (HR), Blood Volume Pulse (BVP), and Temperature (TEMP).

#     Customize your analysis by selecting datasets for visualization and viewing gameplay videos directly on the interface.
#     """, unsafe_allow_html=True)
#     st.title("Graphs and Video Analysis")

#     # Layout configuration: Split the page into two columns
#     video_col, graph_col = st.columns(2)

#     # Video Section
#     # Video Section
#     with video_col:
#         st.subheader("Gameplay Video Playback")
#         video_path = "./data/2025-01-22_20-29-34_with_gaze_interpolated_3.mp4"
#         st.video(video_path)

#     # Graph Section
#     with graph_col:
#         st.subheader("Graphs from Preprocessed Data")

#         # File paths for data files
#         files = {
#             "Gaze Data": "./data/preprocessed_gaze_data.csv",
#             "Input Log": "./data/preprocessed_input_log_data.csv",
#             "Webcam Data": "./data/preprocessed_webcam_data.csv",
#             "ACC": "./data/processed_ACC.csv",
#             "BVP": "./data/processed_BVP.csv",
#             "EDA": "./data/processed_EDA.csv",
#             "HR": "./data/processed_HR.csv",
#             "IBI": "./data/processed_IBI.csv",
#             "TEMP": "./data/processed_TEMP.csv",
#         }

#         sns.set(style="whitegrid")

#         def plot_gaze_data(data):
#             st.subheader("Gaze Heatmaps")
#             fig_left, ax_left = plt.subplots(figsize=(8, 6))
#             sns.kdeplot(x=data['left_gaze_x'], y=data['left_gaze_y'], cmap="Reds", fill=True, ax=ax_left)
#             ax_left.set_title("Left Eye Gaze Heatmap")
#             st.pyplot(fig_left)

#             fig_right, ax_right = plt.subplots(figsize=(8, 6))
#             sns.kdeplot(x=data['right_gaze_x'], y=data['right_gaze_y'], cmap="Blues", fill=True, ax=ax_right)
#             ax_right.set_title("Right Eye Gaze Heatmap")
#             st.pyplot(fig_right)

#         def plot_input_log(data):
#             st.subheader("Input Log Visualizations")

#             # Event Type Distribution
#             event_counts = data['event_type'].value_counts()
#             fig_event, ax_event = plt.subplots(figsize=(10, 6))
#             event_counts.plot(kind='bar', ax=ax_event)
#             ax_event.set_title("Event Type Distribution")
#             ax_event.set_xlabel("Event Type")
#             ax_event.set_ylabel("Frequency")
#             st.pyplot(fig_event)

#             # Mouse Trajectory
#             coords = data['event_data'].str.extract(r'Position: \((\d+), (\d+)\)')
#             data['x'] = coords[0].astype(float)
#             data['y'] = coords[1].astype(float)

#             fig_traj, ax_traj = plt.subplots(figsize=(10, 6))
#             ax_traj.plot(data['x'], data['y'], alpha=0.7, label="Mouse Trajectory")
#             ax_traj.set_title("Mouse Movement Trajectory")
#             ax_traj.set_xlabel("X Position")
#             ax_traj.set_ylabel("Y Position")
#             ax_traj.legend()
#             st.pyplot(fig_traj)

#         def plot_webcam_data(data):
#             st.subheader("Webcam Data Visualizations")

#             # Emotion Distribution
#             emotion_counts = data['emotion'].value_counts()
#             fig_bar, ax_bar = plt.subplots(figsize=(10, 6))
#             emotion_counts.plot(kind='bar', ax=ax_bar, color="skyblue")
#             ax_bar.set_title("Emotion Distribution")
#             ax_bar.set_xlabel("Emotion")
#             ax_bar.set_ylabel("Frequency")
#             st.pyplot(fig_bar)

#             # Emotion Proportion Pie Chart
#             fig_pie, ax_pie = plt.subplots(figsize=(8, 8))
#             emotion_counts.plot(kind='pie', autopct='%1.1f%%', ax=ax_pie)
#             ax_pie.set_title("Emotion Proportion")
#             ax_pie.set_ylabel("")
#             st.pyplot(fig_pie)

#         def plot_acc(data):
#             st.subheader("Accelerometer Data (X, Y, Z)")
#             fig, ax = plt.subplots(figsize=(10, 6))
#             for axis in ['x', 'y', 'z']:
#                 ax.plot(data['time_stamp'], data[axis], label=axis)
#             ax.set_title("Accelerometer Data Over Time")
#             ax.set_xlabel("Time")
#             ax.set_ylabel("Acceleration")
#             ax.legend()
#             st.pyplot(fig)

#         def plot_generic_line(data, column, title, ylabel, color):
#             st.subheader(title)
#             fig, ax = plt.subplots(figsize=(10, 6))
#             ax.plot(data['time_stamp'], data[column], color=color, label=ylabel)
#             ax.set_title(title)
#             ax.set_xlabel("Time")
#             ax.set_ylabel(ylabel)
#             ax.legend()
#             st.pyplot(fig)

#         def plot_generic_scatter(data, column, title, ylabel, color):
#             st.subheader(title)
#             fig, ax = plt.subplots(figsize=(10, 6))
#             ax.scatter(data['time_stamp'], data[column], color=color, label=ylabel)
#             ax.set_title(title)
#             ax.set_xlabel("Time")
#             ax.set_ylabel(ylabel)
#             ax.legend()
#             st.pyplot(fig)

#         # Dynamically display checkboxes for datasets
#         selected_files = []
#         for key in files.keys():
#             if st.checkbox(f"Visualize {key}", value=False):
#                 selected_files.append(key)

#         # Visualization for selected files
#         for key in selected_files:
#             st.write(f"### {key} Dataset")
#             try:
#                 data = pd.read_csv(files[key])

#                 # Apply pd.to_datetime for time_stamp where required
#                 if key in ["ACC", "BVP", "EDA", "HR", "IBI", "TEMP"]:
#                     data['time_stamp'] = pd.to_datetime(data['time_stamp'])

#                 st.write("Sample of the Dataset:")
#                 st.write(data.head())

#                 if key == "Gaze Data":
#                     plot_gaze_data(data)
#                 elif key == "Input Log":
#                     plot_input_log(data)
#                 elif key == "Webcam Data":
#                     plot_webcam_data(data)
#                 elif key == "ACC":
#                     plot_acc(data)
#                 elif key == "BVP":
#                     plot_generic_line(data, 'bvp', "Blood Volume Pulse Over Time", "BVP", "purple")
#                 elif key == "EDA":
#                     plot_generic_line(data, 'eda', "Electrodermal Activity Over Time", "EDA", "green")
#                 elif key == "HR":
#                     plot_generic_line(data, 'hr', "Heart Rate Over Time", "Heart Rate (bpm)", "red")
#                 elif key == "IBI":
#                     plot_generic_scatter(data, 'ibi(t)', "Inter-beat Interval Over Time", "IBI (seconds)", "orange")
#                 elif key == "TEMP":
#                     plot_generic_line(data, 'temp', "Temperature Over Time", "Temperature (°C)", "blue")

#             except Exception as e:
#                 st.error(f"Error loading {key} dataset: {e}")

#         st.success("Selected visualizations rendered successfully.")

if __name__ == "__main__":
    render()
