FROM ubuntu:24.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3 ffmpeg && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/qm-studio
COPY --chmod=644 web_container.py favicon.png ./
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOME=/tmp
ENTRYPOINT ["python3", "-u", "/opt/qm-studio/web_container.py"]
