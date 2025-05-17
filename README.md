# Конфигурация

скопируйте `.env.dist` в `.env` и измените параметры на свои

## Стартовые теги

Теги хранятся в `startup-tags.txt` и каждый раз при запуске система проверяет на наличе каждого тега в базе данных. Если тега нет, то он добавляется в базу данных.

# Запуск проекта

## Запуск проекта

    docker compose -f docker-compose-prod.yml up

## Запуск проекта в режиме разработки

    docker compose up

## Создание миграций

    docker-compose run api alembic revision --autogenerate -m "<название миграции>"

## PSQL

    docker compose exec  -it database bash
    psql -h localhost -p 5432 -U postgres
    \c if_else_db;
