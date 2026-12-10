# Docker: изолированная инфраструктура

Учебная практика: Nginx, Backend API (Python/FastAPI) и PostgreSQL в Docker Compose, разделены на сети FRONTEND, BACKEND и DATABASE.

## Архитектура

```
Пользователь -> Nginx (порт 8080) -> Backend API (8000) -> PostgreSQL (5432)
```

| Сеть | Участники |
|---|---|
| frontend_net | nginx |
| backend_net | nginx, backend |
| database_net (internal) | backend, db |

- Nginx не подключён к database_net, PostgreSQL не подключён к frontend_net и backend_net.
- На хост опубликован только порт 8080 (Nginx). API и PostgreSQL наружу не открыты.
- Данные базы хранятся в томе `pgdata`.

## Требования

Ubuntu 24.04, Docker Engine, Docker Compose v2, curl.

## Запуск

```bash
git clone <адрес репозитория>
cd <папка репозитория>
cp .env.example .env      # затем задать пароль в .env (POSTGRES_PASSWORD)
docker compose up -d --build
docker compose ps
```

Остановка: `docker compose down` (данные сохраняются), `docker compose down -v` (вместе с данными).

## Проверка

```bash
curl -i http://localhost:8080/health
curl http://localhost:8080/items
curl -X POST "http://localhost:8080/items?name=hello"
docker network inspect frontend_net backend_net database_net --format '{{.Name}}: {{range .Containers}}{{.Name}} {{end}}'
docker compose exec nginx getent hosts backend
docker run --rm --network frontend_net busybox nc -zv -w 3 db 5432   # должно быть недоступно
docker compose port nginx 80
```

## Структура

```
compose.yaml          сервисы, сети, том
.env.example          пример переменных окружения (пароль в .env не хранится в репозитории)
nginx/default.conf    конфигурация Nginx
backend/              Dockerfile, requirements.txt, app/main.py
database/init.sql     создание таблицы items
```
