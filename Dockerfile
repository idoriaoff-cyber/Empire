FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir "groq>=0.30,<2" "Pillow>=11.2,<14"
COPY server.py theme_export.py index.html ./
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python", "server.py"]
