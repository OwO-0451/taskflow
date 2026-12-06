# TaskFlow

Учебный REST API-сервис для управления проектами, задачами и комментариями с безопасной аутентификацией. Проект разработан в рамках курса «Информационные технологии в профессиональной деятельности» и демонстрирует полный цикл разработки: от проектирования схемы БД до публикации документации через GitHub Pages.

![Python](https://img.shields.io/badge/python-3.9%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## Возможности

- CRUD-операции для задач (создание, чтение, обновление, удаление)
- Управление проектами и вложенными задачами
- Комментарии к задачам
- Регистрация и вход пользователей с хешированием паролей (bcrypt)
- Автоматическая проверка кода через GitHub Actions (CI)
- Документация API, опубликованная через GitHub Pages

## Стек

- **Язык:** Python 3.9+
- **Фреймворк:** Flask
- **ORM:** Flask-SQLAlchemy
- **База данных:** SQLite
- **Аутентификация:** Flask-Bcrypt (хеширование паролей)
- **CI/CD:** GitHub Actions + flake8
- **Документация:** Markdown + GitHub Pages

## Установка

1. Клонируйте репозиторий:
   ```bash
   git clone https://github.com/OwO-0451/taskflow.git
   cd taskflow
   ```

2. Создайте виртуальное окружение и установите зависимости:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

## Запуск

Запустите сервер разработки:
```bash
python backend/app.py
```

Сервер будет доступен по адресу: http://127.0.0.1:5000

При первом запуске автоматически создаются таблицы в базе данных `backend/instance/taskflow.db`.

## API

Полный список маршрутов смотрите в [документации API](docs/API.md).

Основные эндпоинты:

| Метод | Адрес | Назначение |
|---|---|---|
| GET | `/tasks` | Список всех задач |
| POST | `/tasks` | Создать новую задачу |
| GET | `/tasks/<id>` | Получить одну задачу |
| PUT | `/tasks/<id>` | Обновить задачу |
| DELETE | `/tasks/<id>` | Удалить задачу |
| POST | `/projects` | Создать проект |
| GET | `/projects/<id>/tasks` | Задачи конкретного проекта |
| POST | `/tasks/<id>/comments` | Добавить комментарий |
| GET | `/tasks/<id>/comments` | Комментарии задачи |
| POST | `/auth/register` | Регистрация пользователя |
| POST | `/auth/login` | Вход пользователя |

## CI

Статус автоматических проверок кода: [GitHub Actions](https://github.com/OwO-0451/taskflow/actions)

Workflow запускается при каждом push и pull_request, проверяет синтаксис Python и стиль кода (flake8).

## Структура проекта

```
taskflow/
├── backend/
│   ├── app.py                  # Точка входа, инициализация Flask
│   ├── models.py               # Модели SQLAlchemy (Project, Task, Comment, User)
│   ├── auth.py                 # Blueprint аутентификации (/auth/register, /auth/login)
│   ├── schema.sql              # SQL-скрипт создания БД и триггеров
│   ├── seed.py                 # Скрипт заполнения БД учебными данными
│   └── instance/
│       └── taskflow.db         # Файл базы данных SQLite
├── docs/
│   ├── index.md                # Главная страница GitHub Pages
│   └── API.md                  # Документация API
├── .github/
│   └── workflows/
│       └── ci.yml              # Workflow GitHub Actions
├── requirements.txt            # Зависимости Python
├── .gitignore                  # Исключения для Git
└── README.md                   # Этот файл
```

## Документация

Опубликованная версия документации доступна на GitHub Pages:
https://OwO-0451.github.io/taskflow/

## Лицензия

Данный проект распространяется под лицензией MIT. С подробными условиями вы можете ознакомиться в файле `LICENSE`.