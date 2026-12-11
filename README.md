# Docker: изолированная инфраструктура

Учебная практика: Nginx, Backend API (Python/FastAPI) и PostgreSQL в Docker Compose. Контейнеры разделены на три сети: FRONTEND, BACKEND и DATABASE.

## Архитектура

![Архитектура](arh.jpg)

```
Пользователь -> Nginx (порт 8080) -> Backend API (8000) -> PostgreSQL (5432)
```

| Сеть | Участники |
|---|---|
| frontend_net | nginx |
| backend_net | nginx, backend |
| database_net (internal) | backend, db |

- Nginx не подключён к database_net, PostgreSQL не подключён к frontend_net и backend_net.
- Наружу опубликован только порт 8080 (Nginx). API и PostgreSQL недоступны с хоста.
- Данные базы хранятся в томе `pgdata`.

## Требования

Linux (проверено на Ubuntu 24.04), Docker Engine, Docker Compose v2, Git, curl. Свободный порт 8080.

## Запуск

```bash
git clone https://github.com/AventurineMeow/docker-.git
cd docker-
cp .env.example .env
nano .env                       # заменить change_me на свой пароль
docker compose up -d --build
docker compose ps
```

Через 10-20 секунд у всех сервисов должен быть статус `running`, а у `db` и `backend` — `healthy`.

## Проверка работы

| Что проверяем | Команда | Ожидаемый результат |
|---|---|---|
| Доступ через Nginx | `curl -i http://localhost:8080/health` | `HTTP/1.1 200 OK`, `{"status":"ok"}` |
| Чтение из БД | `curl http://localhost:8080/items` | список записей `first item`, `second item` |
| Запись в БД | `curl -X POST "http://localhost:8080/items?name=hello"` | `{"id":3,"name":"hello"}` |
| Участники сетей | `docker network inspect frontend_net backend_net database_net --format '{{.Name}}: {{range .Containers}}{{.Name}} {{end}}'` | nginx во frontend_net и backend_net, backend и db в database_net |
| DNS внутри сети | `docker compose exec nginx getent hosts backend` | IP-адрес сервиса backend |
| Изоляция БД | `docker run --rm --network frontend_net busybox nc -zv -w 3 db 5432` | ошибка `bad address 'db'` (соединения нет) |
| Опубликованные порты | `docker compose port nginx 80` и `docker ps` | наружу открыт только 8080 у Nginx |

## Данные, отказ и восстановление

```bash
# Данные сохраняются после пересоздания контейнера БД
docker compose stop db
docker compose rm -f db
docker compose up -d db
curl http://localhost:8080/items        # записи на месте

# Отказ Backend
docker compose stop backend
curl -i http://localhost:8080/health    # 502 Bad Gateway
docker compose logs --tail=15 nginx     # ошибка в логе Nginx

# Восстановление
docker compose start backend
curl -i http://localhost:8080/health    # 200 OK
```

## Остановка

```bash
docker compose down          # остановить, данные сохраняются
docker compose down -v       # остановить и удалить данные
```

## Структура проекта

```
compose.yaml          сервисы, сети, том
.env.example          пример переменных окружения (настоящий .env в репозиторий не входит)
nginx/default.conf    конфигурация Nginx
backend/              Dockerfile, requirements.txt, app/main.py
database/init.sql     создание таблицы items
docs/                 архитектурная схема
```
