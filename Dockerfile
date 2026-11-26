FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends firefox-esr wget ca-certificates \
 && wget -q https://github.com/mozilla/geckodriver/releases/download/v0.35.0/geckodriver-v0.35.0-linux64.tar.gz \
 && tar -xzf geckodriver-v0.35.0-linux64.tar.gz -C /usr/local/bin \
 && rm geckodriver-v0.35.0-linux64.tar.gz \
 && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY app/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ .

CMD ["python3", "api.py"]
