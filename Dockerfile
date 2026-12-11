# Use Python 3.12
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose Flask port
EXPOSE 5000

# Allow Flask to listen on all interfaces inside Docker
ENV HOST=0.0.0.0

# Start the application
CMD ["python", "app.py"]