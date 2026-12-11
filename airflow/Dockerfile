FROM apache/airflow:3.1.8

USER root

RUN apt-get update \
&& apt-get install -y --no-install-recommends curl \
&& rm -rf /var/lib/apt/lists/*

# Install Docker Compose plugin
RUN mkdir -p /usr/local/lib/docker/cli-plugins \
&& curl -SL https://github.com/docker/compose/releases/download/v2.39.4/docker-compose-linux-aarch64 \
-o /usr/local/lib/docker/cli-plugins/docker-compose \
&& chmod +x /usr/local/lib/docker/cli-plugins/docker-compose

ENV PYTHONPATH="/app/src"
USER airflow