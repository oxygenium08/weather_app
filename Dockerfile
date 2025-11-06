FROM python:3.10-slim

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Копируем файлы зависимостей
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Копируем весь проект в контейнер
COPY . /app/

ENV PYTHONUNBUFFERED=1
ENV DJANGO_SETTINGS_MODULE=test_project.settings

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
