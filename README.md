# АгроЛаб

[![CI](https://github.com/Glaz874/scrum-lab-project/actions/workflows/ci.yml/badge.svg)](https://github.com/Glaz874/scrum-lab-project/actions/workflows/ci.yml)

**Система учёта заявок на оборудование и лабораторные ресурсы факультета агрономии.**

Командный проект группы 52141 («Прикладная информатика», 3 курс) по дисциплине
«Программная инженерия», осенний семестр 2026/2027.

## Проблема и пользователи

Оборудование факультета (микроскопы, весы, сушильные шкафы, спектрофотометры,
почвенные буры) бронируется устно, через чаты и бумажные журналы. Из-за этого
возникают накладки по времени, заявки теряются, а лаборант не видит, что и когда
выдано. АгроЛаб собирает заявки в одном месте и не допускает пересечений по времени.

Пользователи: студенты и аспиранты, преподаватели, лаборант.

## Ключевые функции первого релиза

- каталог оборудования с фильтром по лаборатории и состоянию;
- заявка на бронирование на период дат с проверкой пересечений и лимитов по роли;
- согласование заявок лаборантом (одобрить / отклонить) и отмена заявки;
- список «Мои заявки» и статусы заявок.

## Состав команды и роли

| Участник | Стартовая роль | GitHub |
|---|---|---|
| Иванов Олег Константинович | тимлид, DevOps-инженер | [@Glaz874](https://github.com/Glaz874) |
| Першин Никита Гюлашевич | аналитик (требования, документация, учёт) | [@Glaz874](https://github.com/Glaz874) |
| Девятов Илья Ринатович | разработчик | [@Glaz874](https://github.com/Glaz874) |
| Замалиев Владимир Николаевич | тестировщик | [@Glaz874](https://github.com/Glaz874) |

Вся команда работает с общего аккаунта; вклад участников фиксируется в
трекере (метки `role:*`) и протоколах встреч в `docs/protocols/`.

## Технологии

Python 3.12, Flask, SQLite, pytest, ruff, GitHub Actions, Docker.

## Как запустить

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
flask --app app run --debug
```

Приложение откроется на http://127.0.0.1:5000. База SQLite создаётся автоматически
в каталоге `instance/` и заполняется демо-данными.

Тесты и линтер: `pytest` и `ruff check .`

Без `--debug` задайте `SECRET_KEY`: `SECRET_KEY=... flask --app app run`.

### Docker

```bash
docker build -t agrolab .
docker run -p 8000:8000 -e SECRET_KEY=... -v agrolab-data:/data agrolab
```

Подробности — в [docs/ci-cd.md](docs/ci-cd.md).

## Документация

- правила работы команды: [CONTRIBUTING.md](CONTRIBUTING.md);
- состав авторов: [authors.md](authors.md);
- протоколы встреч: [docs/protocols/](docs/protocols/);
- шаблоны: [docs/templates/](docs/templates/);
- план проекта: [docs/plan/](docs/plan/), требования: [docs/requirements/](docs/requirements/);
- архитектура: [docs/architecture/](docs/architecture/), модели: [docs/uml/](docs/uml/);
- тестирование: [docs/testing/](docs/testing/), качество: [docs/quality/](docs/quality/);
- CI/CD и Docker: [docs/ci-cd.md](docs/ci-cd.md).
