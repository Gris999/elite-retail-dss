# Imagen de la aplicación (Flask + ETL + análisis). Versiones fijadas en requirements.txt.
FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
COPY etl etl
COPY sql sql
COPY analisis analisis
RUN useradd --create-home elite
USER elite
ENV APP_HOST=0.0.0.0 APP_PORT=8800
EXPOSE 8800
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD python -c "import urllib.request,sys; sys.exit(urllib.request.urlopen('http://localhost:8800/api/salud').status!=200)"
CMD ["python", "app/servidor.py"]
