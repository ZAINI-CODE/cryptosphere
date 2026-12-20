FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 BIND_HOST=0.0.0.0 PORT=5000 DATABASE_PATH=/data/history.sqlite3 HTTPS_ONLY=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --uid 10001 lab && mkdir /data && chown lab /data
COPY app.py LICENSE ./
COPY sphere/ sphere/
COPY ciphers/ ciphers/
COPY templates/ templates/
COPY static/ static/
USER lab
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=4s --start-period=15s CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ['PORT']+'/health',timeout=3)"
CMD ["python","app.py"]
