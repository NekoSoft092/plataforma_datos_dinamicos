#!/usr/bin/env bash

set -euo pipefail

project_dir="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$project_dir"

# Poetry installation check
if ! command -v poetry &> /dev/null
then
    echo "Poetry is not installed. Installing Poetry..."
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
    echo "Poetry was installed successfully."
else
    echo "Poetry is already installed."
fi

# Start the databases using the variables in .env and wait until they accept connections.
docker compose up -d --wait

# Install dependencies.
poetry install

cd src

# Launch the application.
poetry run python main.py
