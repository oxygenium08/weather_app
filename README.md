# Weather App

Django-приложение для получения погодных данных с API OpenWeatherMap. 
В качестве базы данных используется PostgreSQL. 
Проект можно запускать через Docker Compose.

---

## Возможности

- Получение погоды через OpenWeatherMap API
- Кэширование результатов
- Просмотр истории запросов с фильтрацией и пагинацией
- Экспорт истории запросов в CSV
- Проверка состояния системы (health check)

---

## Требования

- Docker
- Docker Compose

---

## Переменные окружения

скопируйте переменные из файла '.env.sample' в '.env' и заполните свои значения

---

## Быстрый старт с Docker Compose

### 1. Собрать контейнер
docker-compose build

### 2. Запустить контейнер
docker-compose up

### 3. Применить миграции
docker-compose exec web python manage.py migrate

---

## Запуск тестов
docker-compose exec web pytest -v
