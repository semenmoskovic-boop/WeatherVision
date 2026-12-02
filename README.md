# WeatherVision

Погодное приложение на Python + PySide6 с интерфейсом в стиле Glassmorphism.

## Возможности

- Поиск городов по всему миру.
- Фильтр поиска «Россия» — поиск населённых пунктов России через Open-Meteo Geocoding API.
- Выбор нужного города из списка совпадений с указанием региона и страны.
- Текущая погода: температура, ощущается как, влажность, ветер и давление.
- Почасовой график температуры на ближайшие 24 часа.
- Прогноз на 7 дней.
- Избранные города с сохранением в SQLite.
- Переключение °C / °F с сохранением настройки.
- Open-Meteo — API-ключ не требуется.

## Требования

- Windows 10/11 (также возможно использование на Linux/macOS).
- Python 3.10 или новее.
- Подключение к интернету.

## Установка и запуск в Windows PowerShell

Откройте PowerShell в папке проекта и выполните:

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py main.py
```

Если PowerShell блокирует активацию окружения, можно не активировать его, а использовать Python из окружения напрямую:

```powershell
py -m venv .venv
py -m pip install -r requirements.txt
py main.py
```

Для гарантированной установки именно в виртуальное окружение используйте:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Сборка EXE

Из активированного виртуального окружения:

```powershell
pyinstaller --noconfirm --clean --windowed --name WeatherVision main.py
```

Готовая программа появится в `dist\WeatherVision\WeatherVision.exe` (или в `dist\WeatherVision.exe`, в зависимости от версии/режима PyInstaller).

## Данные и избранное

Настройки и избранные города сохраняются в SQLite в папке пользователя:

- Windows: `%USERPROFILE%\.weathervision\weather_vision.db`
- Linux/macOS: `~/.weathervision/weather_vision.db`

## Поиск городов России

По умолчанию поиск ограничен Россией: введите название города и нажмите «Найти город».
Фильтр «Весь мир» включает международный поиск. Для российского режима приложение
дополнительно проверяет код страны RU на своей стороне, удаляет повторяющиеся
географические записи и поднимает точные совпадения в начало списка.

Поиск использует географическую базу Open-Meteo. Наличие каждого отдельного населённого пункта зависит от полноты этой базы; приложение не содержит вручную загруженный реестр абсолютно всех населённых пунктов России.

## Источники данных

- Geocoding API: https://open-meteo.com/en/docs/geocoding-api
- Forecast API: https://open-meteo.com/en/docs
