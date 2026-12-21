# CI/CD и запуск в контейнере

## Конвейер (`.github/workflows/ci.yml`)

| Задание | Когда | Что делает |
|---|---|---|
| `test` | каждый push в `main` и каждый pull request | ставит зависимости, `ruff check .`, `pytest` (порог покрытия 80 %) |
| `docker` | после `test` | собирает образ, запускает контейнер и проверяет, что `/login` отвечает 200 (проверка «развёртывания») |
| `publish` | только на теге `v*` | публикует образ в GitHub Container Registry |

Слияние в `main` защищено правилами ветки: обязательны pull request, одно одобрение ревьюера
и успешные проверки `test` и `docker`. При падении тестов или линтера кнопка слияния заблокирована.

## Запуск в Docker

```bash
docker build -t agrolab .
docker run -d --name agrolab -p 8000:8000 \
  -e SECRET_KEY="длинная-случайная-строка" \
  -v agrolab-data:/data agrolab
# открыть http://localhost:8000
```

Или готовый образ релиза:

```bash
docker run -d -p 8000:8000 -e SECRET_KEY="..." -v agrolab-data:/data \
  ghcr.io/glaz874/scrum-lab-project:latest
```

- `SECRET_KEY` обязателен (иначе приложение откажется стартовать — TD-02).
- База SQLite хранится в томе `/data`; без тома данные пропадут вместе с контейнером.

## Как выпустить релиз

1. Убедиться, что `main` зелёная.
2. `git tag -a vX.Y.Z -m "..." && git push origin vX.Y.Z` — конвейер опубликует образ.
3. Создать GitHub Release с заметками (разделы: что нового, исправления, известные ограничения).
