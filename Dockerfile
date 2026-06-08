# Start with official Python image
FROM python:3.11-slim

# Set working directory inside container
WORKDIR /app

# Copy requirements first (for better caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the code
COPY solver_engine/ ./solver_engine/
COPY raw_worker.py .

# Run the worker
CMD ["python", "raw_worker.py"]