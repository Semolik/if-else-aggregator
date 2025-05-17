FROM postgis/postgis:17-3.5


RUN apt-get update \
    && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    wget \
    git \
    postgresql-server-dev-17 \
    && rm -rf /var/lib/apt/lists/* \
    && git clone --branch v0.8.0 https://github.com/pgvector/pgvector.git /tmp/pgvector \
    && cd /tmp/pgvector \
    && make \
    && make install \
    && cd - \
    && apt-get purge -y --auto-remove build-essential postgresql-server-dev-17 libpq-dev wget git \
    && rm -rf /tmp/pgvector


COPY ./docker-entrypoint-initdb.d/ /docker-entrypoint-initdb.d/