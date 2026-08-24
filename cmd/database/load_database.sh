# docker compose up -d
docker-compose up -d

# make migrations
cd src

poetry shell

alembic revision --autogenerate -m "Initial migrations"