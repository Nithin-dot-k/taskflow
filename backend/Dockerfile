# 1. Base Image: Use official, lightweight Python 3.12 Linux
FROM python:3.12-slim

# 2. Set environment variables to prevent Python from writing .pyc files and buffer logs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 3. Create and set the working directory inside the container
WORKDIR /app

# 4. Copy dependency list first (Docker caches this layer!)
COPY requirements.txt /app/

# 5. Install dependencies inside the container
RUN pip install --no-cache-dir --timeout 1000 --retries 10 -r requirements.txt

# 6. Copy the rest of the backend application code into the container
COPY . /app/

# 7. Expose port 8000 for FastAPI
EXPOSE 8000

# 8. Command to run when the container starts
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]