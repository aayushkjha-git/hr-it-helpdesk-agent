FROM python:3.11-slim

WORKDIR /app

# Install system dependencies needed for PostgreSQL & audio
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python libraries
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy Streamlit theme, project code, and policy documents
COPY .streamlit/ ./.streamlit/
COPY data/ ./data/
COPY src/ ./src/
COPY tests/ ./tests/

# Copy project code and policy documents
COPY data/ ./data/
COPY src/ ./src/
COPY tests/ ./tests/

EXPOSE 8501

CMD ["streamlit", "run", "src/app.py", "--server.port=8501", "--server.address=0.0.0.0"]