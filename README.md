# Запуск

Windows, PowerShell, Python 3.11. Команды выполняются из корня репозитория.

## Сетевые сервисы

Запустить Docker Desktop в режиме Linux-контейнеров.

```powershell
.\START_NETWORK.cmd
```

FastAPI — http://127.0.0.1:8000/docs. Статистика Django — http://127.0.0.1:8001/statistics/.

Остановка сервисов

```powershell
docker compose -f network/compose.yaml down
```

## Нечёткая логика и нейронные сети

Установка зависимостей, расчёт моделей и создание отчётов

```powershell
.\START_FUZZY.cmd
```

Оценка производственного риска

```powershell
.\.venv\Scripts\python.exe fuzzy/production/gui.py
```

Инвестиционный дашборд

```powershell
.\.venv\Scripts\python.exe -m streamlit run fuzzy/investment/dashboard.py
```

Консольная оценка инвестиционного проекта

```powershell
.\.venv\Scripts\python.exe fuzzy/investment/menu.py
```

## Состав версии

Основа — [semester-projects-final](https://github.com/mcsxcllrq/semester-projects-final). Сетевой пример ведёт заявки лаборатории электроники. Для одного источника питания зарегистрированы два обращения. В инвестиционном проекте добавлен разбор ошибок по отраслям на тестовой выборке. Основные модели, отчёты и исходные условия общие с базовым проектом.

Проверка демонстрационных данных без Docker:

```powershell
python network/demo.py
```

Пересчёт отраслевой таблицы после установки научных зависимостей:

```powershell
.\.venv\Scripts\python.exe fuzzy/investment/sector_review.py
```

Результат — `fuzzy/investment/results/sector_review.csv`. В дашборде таблица находится на вкладке «Метрики».
