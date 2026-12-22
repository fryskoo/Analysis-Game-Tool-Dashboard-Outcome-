import os
import subprocess
import sys
from typing import Generator, List


def chunk_list(
    lst: List[str], chunk_size: int
) -> Generator[List[str], None, None]:
    """
    Splits a list into chunks of a specified size.

    Args:
        lst (List[str]): The list to be split into chunks.
        chunk_size (int): The size of each chunk.

    Yields:
        List[str]: Each chunk of the original list.
    """
    for i in range(0, len(lst), chunk_size):
        yield lst[i : i + chunk_size]


def run_command(command: str) -> None:
    """
    Executes a shell command and handles errors.

    Args:
        command (str): The shell command to be executed.

    Prints:
        The standard output or error message of the command execution.

    Exits the program if the command fails.
    """
    try:
        # Use subprocess.run to execute the command and capture its output
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        # Print the standard output of the command
        print("run_command : Output:/n", result.stdout)

    except subprocess.CalledProcessError as e:
        # Print the error output if the command fails
        print(f"run_command : Error : {e.stderr}")
        sys.exit(1)


if __name__ == "__main__":
    """
    Main function to process images using OpenFace FaceLandmarkImg.exe.

    Steps:
    1. Get the path to the images directory from the command line argument.
    2. Create directories for storing images and temporary output.
    3. Chunk the image list and run the OpenFace executable on each chunk.
    4. Clean up by deleting the images directory after processing.
    """
    # Define the path to the executable
    # path_to_exe = "C:/OpenFace_2.2.0/FeatureExtraction.exe" #nick
    path_to_exe = "D:/IT/HBO\Year-4/Rami-test/deployment/gdat/OpenFace_2.2.0/FeatureExtraction.exe"  # Rami

    # Define the directory where images are stored, based on the provided session
    video_dir = r"../Data/recordings/webcam/"

    os.makedirs(video_dir, exist_ok=True)
    print(f"openface_cli : main : {video_dir = }")

    # Get a list of image files in the directory
    path_to_img = os.listdir(video_dir)
    print(f"openface_cli : main : {path_to_img = }")

    # Define the output directory for temporary files
    path_to_out_dir = r"../Data/tmp"
    os.makedirs(path_to_out_dir, exist_ok=True)

    # Check if the number of images exceeds 100, if so, chunk them
    if len(path_to_img) > 100:
        for chunk in chunk_list(path_to_img, 100):
            print(f"openface_cli : main : {chunk = }")
            # Create the command line argument for the images in this chunk
            img_files = " ".join([f'-f "{video_dir + img}"' for img in chunk])
            print(f"openface_cli : main : {img_files = }")
            # Build the full command to execute
            command = f"{path_to_exe} {img_files} -out_dir {path_to_out_dir}"
            print(f"openface_cli : main : {command = }")
    else:
        # If fewer than 100 images, process them all in one go
        img_files = " ".join(
            [f'-f "{video_dir + img}"' for img in path_to_img]
        )
        command = f"{path_to_exe} {img_files} -out_dir {path_to_out_dir}"
        print(f"{command = }")

    # Run the command
    run_command(command)

    # Clean up: delete the directory after processing
    # print(f"openface_cli.py : delete dir {video_dir}")
    # shutil.rmtree(video_dir)
