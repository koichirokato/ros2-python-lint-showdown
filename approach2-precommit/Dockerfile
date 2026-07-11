# build context = repo root (see docker-compose.yml)
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    pre-commit \
    flake8 \
    flake8-functions \
    flake8-import-order \
    flake8-pep585 \
    mypy

WORKDIR /repo
COPY approach2-precommit/.flake8 .
COPY approach2-precommit/mypy.ini .
COPY approach2-precommit/.pre-commit-config.yaml .
COPY shared/sample_nodes ./sample_nodes

# pre-commit assumes a git repo, so initialize and commit one for the demo
RUN git init -q && git config user.email demo@example.com && git config user.name demo \
    && git add -A && git commit -q -m "demo init" \
    && pre-commit install-hooks

CMD ["pre-commit", "run", "--all-files", "--verbose"]
