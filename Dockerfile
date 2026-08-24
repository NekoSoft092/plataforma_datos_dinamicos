FROM python:3.12-slim-buster

RUN apt update 
RUN pip install poetry==2.4.1

ENV POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=1 \
    POETRY_VIRTUALENVS_CREATE=1 \
    POETRY_CACHE_DIR=/tmp/poetry_cache

WORKDIR /app

COPY ./src /app/src
COPY ./pyproject.toml /app
COPY ./.env /app/.env

EXPOSE 8000

RUN poetry install  && rm -rf $POETRY_CACHE_DIR

ENTRYPOINT [ "poetry", "run", "python", "src/main.py" ]