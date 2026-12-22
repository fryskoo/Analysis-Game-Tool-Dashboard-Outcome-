@echo off
REM Activate the Anaconda environment
call conda activate whisper_env_2

REM Change to the directory containing the Streamlit app
cd /d "C:\Users\neilr\Documents\BUAS year 3\Block A\Test\streamlit"

REM Run the Streamlit app
streamlit run app.py

REM Pause to keep the terminal open for debugging if there’s an error
pause
