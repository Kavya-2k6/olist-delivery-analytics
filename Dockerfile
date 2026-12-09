# Start from an official Python 3.13 image, with a small Linux system inside
FROM python:3.13-slim

# All following commands run inside this folder in the container
WORKDIR /app

# Copy only the requirements first, so Docker can reuse this step if the code changes
COPY requirements.txt .

# Install the libraries from the local wheels folder, with no internet access and no download caches
COPY wheels/ /wheels/
RUN pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt

# Copy the project code, the exported summaries, and the saved model
COPY src/ src/
COPY app/ app/
COPY data_export/ data_export/
COPY models/ models/

# Tell Docker which port the app listens on
EXPOSE 8501

# Start the Streamlit app when the container runs
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501"]