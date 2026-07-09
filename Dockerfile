FROM python:3.12-slim # Uses an official, highly optimized, lightweight Linux image pre-installed with Python 3.12
WORKDIR /app # Sets the isolated internal directory path where all subsequent commands will run inside the container
COPY requirements.txt . # Copies the dependencies manifest file from your local workspace straight into the container environment
RUN pip install --no-cache-dir -r requirements.txt # Executes pip inside the container to install all frameworks without storing temporary cache data
COPY . . # Copies all your application code files (main.py, models.py, etc.) into the container working directory
EXPOSE 8000 # Documents and informs the container runtime that the application inside listens on network port 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"] # Defines the default executable command array to boot your FastAPI server on container launch