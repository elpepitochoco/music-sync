FROM python:3.11.16-slim-bookworm@sha256:a36c24f9cbdf4fd0f52d67f0823eeac19c2028c637cecc392d97f980d4fec56b
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg=7:5.1.9-0+deb12u1 \
    && ffmpeg -version && ffprobe -version && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY music_sync/*.py music_sync/
USER 10001:10001
ENTRYPOINT ["python", "-u", "-B", "-m", "music_sync.distribution"]
CMD ["run"]
