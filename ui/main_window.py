from datetime import datetime

from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QFrame, QLabel,
    QPushButton, QLineEdit, QStackedWidget, QGridLayout, QMessageBox,
    QComboBox, QListWidget, QListWidgetItem, QInputDialog, QScrollArea
)

from weather_api import WeatherAPI, describe_code
from storage import Storage
from ui.widgets import make_card, TemperatureChart


def city_label(place):
    parts = [place.get("name", "")]
    admin = place.get("admin1", "")
    country = place.get("country", "")
    if admin and admin != parts[0]:
        parts.append(admin)
    if country:
        parts.append(country)
    return ", ".join(part for part in parts if part)


class Worker(QThread):
    success = Signal(object)
    failure = Signal(str)

    def __init__(self, task, *args):
        super().__init__()
        self.task = task
        self.args = args

    def run(self):
        try:
            self.success.emit(self.task(*self.args))
        except Exception as exc:
            self.failure.emit(str(exc))


class WeatherVisionWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.api = WeatherAPI()
        self.storage = Storage()
        self.current_place = None
        self.weather_data = None
        self.unit = self.storage.get_setting("unit", "°C")
        self.workers = []

        self.setWindowTitle("WeatherVision — Weather Intelligence")
        self.resize(1240, 820)
        self.setMinimumSize(980, 680)

        root = QWidget()
        root.setObjectName("Root")
        self.setCentralWidget(root)
        main = QHBoxLayout(root)
        main.setContentsMargins(18, 18, 18, 18)
        main.setSpacing(16)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(220)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(15, 22, 15, 18)
        side.setSpacing(8)

        brand = QLabel("◈ WeatherVision")
        brand.setObjectName("Brand")
        side.addWidget(brand)

        tagline = QLabel("WEATHER EXPERIENCE")
        tagline.setObjectName("Muted")
        tagline.setStyleSheet("font-size:9px; letter-spacing:2px;")
        side.addWidget(tagline)
        side.addSpacing(24)

        self.stack = QStackedWidget()
        self.dashboard = self.build_dashboard()
        self.forecast_page = self.build_forecast_page()
        self.favorites_page = self.build_favorites_page()
        self.settings_page = self.build_settings_page()
        for page in (
            self.dashboard, self.forecast_page,
            self.favorites_page, self.settings_page
        ):
            self.stack.addWidget(page)

        self.nav_buttons = []
        for index, (name, glyph) in enumerate([
            ("Сейчас", "◉"),
            ("7 дней", "▦"),
            ("Избранное", "☆"),
            ("Настройки", "⚙"),
        ]):
            button = QPushButton(f"{glyph}   {name}")
            button.setObjectName("Nav")
            button.setCheckable(True)
            button.clicked.connect(
                lambda checked=False, idx=index: self.navigate(idx)
            )
            side.addWidget(button)
            self.nav_buttons.append(button)

        side.addStretch()
        mini = QFrame()
        mini.setObjectName("GlassCard")
        mini_layout = QVBoxLayout(mini)
        mini_layout.addWidget(QLabel("Погода рядом"))
        mini_layout.addWidget(QLabel(
            "Ищите города по всему миру или только в России "
            "и сохраняйте любимые места."
        ))
        side.addWidget(mini)

        content = QVBoxLayout()
        top = QHBoxLayout()

        self.search = QLineEdit()
        self.search.setPlaceholderText("Введите город, например Москва…")
        self.search.returnPressed.connect(self.search_city)
        self.search.setMinimumHeight(42)

        self.country_filter = QComboBox()
        self.country_filter.addItems(["Россия", "Весь мир"])
        self.country_filter.setCurrentText("Россия")
        self.country_filter.setMinimumHeight(42)
        self.country_filter.setToolTip("Ограничить поиск городами России")

        search_btn = QPushButton("Найти город")
        search_btn.setObjectName("Primary")
        search_btn.clicked.connect(self.search_city)

        self.refresh_btn = QPushButton("↻")
        self.refresh_btn.setToolTip("Обновить погоду")
        self.refresh_btn.clicked.connect(self.refresh_weather)

        self.unit_btn = QPushButton(self.unit)
        self.unit_btn.setToolTip("Переключить °C / °F")
        self.unit_btn.clicked.connect(self.toggle_unit)

        top.addWidget(self.search, 1)
        top.addWidget(self.country_filter)
        top.addWidget(search_btn)
        top.addWidget(self.refresh_btn)
        top.addWidget(self.unit_btn)

        content.addLayout(top)
        self.status = QLabel("Найдите город, чтобы загрузить актуальную погоду.")
        self.status.setObjectName("Muted")
        content.addWidget(self.status)
        content.addWidget(self.stack, 1)

        main.addWidget(sidebar)
        main.addLayout(content, 1)

        self.navigate(0)
        self.search.setText("Москва")
        QTimer.singleShot(350, self.search_city)

    def page_header(self, title, subtitle):
        box = QVBoxLayout()
        heading = QLabel(title)
        heading.setObjectName("PageTitle")
        subheading = QLabel(subtitle)
        subheading.setObjectName("Muted")
        box.addWidget(heading)
        box.addWidget(subheading)
        return box

    def build_dashboard(self):
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setSpacing(14)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        body = QWidget()
        root = QVBoxLayout(body)
        root.setSpacing(15)

        root.addLayout(self.page_header(
            "Погода сейчас", "Актуальные условия и ближайшие изменения"
        ))

        self.hero = QFrame()
        self.hero.setObjectName("HeroCard")
        hero_layout = QHBoxLayout(self.hero)
        hero_layout.setContentsMargins(25, 22, 25, 22)

        left = QVBoxLayout()
        self.city_name = QLabel("Выберите город")
        self.city_name.setStyleSheet("font-size:20px;font-weight:700;")
        self.local_time = QLabel("—")
        self.local_time.setObjectName("Muted")
        self.condition = QLabel("Ожидание данных…")
        self.condition.setObjectName("Muted")
        self.hero_temp = QLabel("--°")
        self.hero_temp.setObjectName("HeroTemp")

        left.addWidget(self.city_name)
        left.addWidget(self.local_time)
        left.addSpacing(8)
        left.addWidget(self.hero_temp)
        left.addWidget(self.condition)

        self.hero_icon = QLabel("🌍")
        self.hero_icon.setObjectName("HeroIcon")
        self.hero_icon.setAlignment(Qt.AlignCenter)

        hero_right = QVBoxLayout()
        hero_right.addWidget(self.hero_icon, 1)
        self.favorite_btn = QPushButton("☆  В избранное")
        self.favorite_btn.clicked.connect(self.add_current_favorite)
        hero_right.addWidget(self.favorite_btn, 0, Qt.AlignHCenter)

        hero_layout.addLayout(left, 1)
        hero_layout.addLayout(hero_right, 1)
        root.addWidget(self.hero)

        grid = QGridLayout()
        grid.setSpacing(12)
        self.metrics = {}
        metric_defs = [
            ("Ощущается как", "—", "Температура по ощущениям", "🌡️"),
            ("Влажность", "—", "Относительная влажность", "💧"),
            ("Ветер", "—", "Скорость ветра", "💨"),
            ("Давление", "—", "На уровне поверхности", "◉"),
        ]
        for index, definition in enumerate(metric_defs):
            card, value_label, _ = make_card(*definition)
            self.metrics[definition[0]] = (value_label, None)
            grid.addWidget(card, index // 2, index % 2)
        root.addLayout(grid)

        hourly_card = QFrame()
        hourly_card.setObjectName("GlassCard")
        hourly_layout = QVBoxLayout(hourly_card)
        hourly_heading = QLabel("Ближайшие 24 часа")
        hourly_heading.setStyleSheet("font-size:17px;font-weight:700;")
        hourly_layout.addWidget(hourly_heading)
        self.chart = TemperatureChart()
        hourly_layout.addWidget(self.chart)
        root.addWidget(hourly_card)
        root.addStretch()

        scroll.setWidget(body)
        outer.addWidget(scroll)
        return page

    def build_forecast_page(self):
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setSpacing(14)
        outer.addLayout(self.page_header(
            "Прогноз на 7 дней",
            "Планируйте неделю с обзором дневной и ночной температуры"
        ))

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        content = QWidget()
        self.forecast_cards = QVBoxLayout(content)
        self.forecast_cards.setSpacing(10)
        self.forecast_cards.addStretch()
        scroll.setWidget(content)
        outer.addWidget(scroll, 1)
        return page

    def build_favorites_page(self):
        page = QWidget()
        root = QVBoxLayout(page)
        root.setSpacing(14)
        root.addLayout(self.page_header(
            "Избранные города",
            "Быстрый доступ к местам, за которыми вы следите"
        ))

        row = QHBoxLayout()
        self.favorite_list = QListWidget()
        self.favorite_list.itemDoubleClicked.connect(self.open_favorite)
        row.addWidget(self.favorite_list, 1)

        controls = QVBoxLayout()
        open_btn = QPushButton("Открыть город")
        open_btn.setObjectName("Primary")
        open_btn.clicked.connect(self.open_favorite)
        remove_btn = QPushButton("Удалить из избранного")
        remove_btn.clicked.connect(self.remove_favorite)
        controls.addWidget(open_btn)
        controls.addWidget(remove_btn)
        controls.addStretch()
        row.addLayout(controls)

        root.addLayout(row, 1)
        self.refresh_favorites()
        return page

    def build_settings_page(self):
        page = QWidget()
        root = QVBoxLayout(page)
        root.setSpacing(15)
        root.addLayout(self.page_header(
            "Настройки", "Настройте отображение приложения"
        ))

        card = QFrame()
        card.setObjectName("GlassCard")
        layout = QVBoxLayout(card)
        layout.addWidget(QLabel("Единицы измерения"))

        self.settings_unit = QComboBox()
        self.settings_unit.addItems(["°C", "°F"])
        self.settings_unit.setCurrentText(self.unit)
        self.settings_unit.currentTextChanged.connect(self.change_unit)
        layout.addWidget(self.settings_unit)
        layout.addSpacing(12)
        layout.addWidget(QLabel("Источник прогноза: Open-Meteo"))
        layout.addWidget(QLabel(
            "Приложение использует открытый API и не требует ключа доступа. "
            "Для загрузки погоды необходимо подключение к интернету."
        ))
        root.addWidget(card)
        root.addStretch()
        return page

    def navigate(self, index):
        self.stack.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)
        if index == 2:
            self.refresh_favorites()

    def launch(self, task, success, *args):
        worker = Worker(task, *args)
        worker.success.connect(success)
        worker.failure.connect(self.show_error)
        worker.finished.connect(
            lambda: self.workers.remove(worker)
            if worker in self.workers else None
        )
        self.workers.append(worker)
        self.status.setText("Загрузка данных…")
        worker.start()

    def search_city(self):
        query = self.search.text().strip()
        if len(query) < 2:
            QMessageBox.information(
                self, "Поиск города", "Введите минимум два символа."
            )
            return

        country_code = (
            "RU" if self.country_filter.currentText() == "Россия" else None
        )

        # Важно: передаём query и country_code в WeatherAPI.search_city.
        self.launch(
            self.api.search_city,
            lambda results: self.city_results(query, results),
            query,
            country_code,
        )

    def city_results(self, query, results):
        if not results:
            self.status.setText("Город не найден. Попробуйте другое написание.")
            QMessageBox.information(
                self, "Ничего не найдено",
                f"Не удалось найти город «{query}». "
                "Проверьте написание или выберите «Весь мир»."
            )
            return

        if len(results) == 1:
            self.select_place(results[0])
            return

        options = [city_label(place) for place in results]
        chosen, ok = QInputDialog.getItem(
            self, "Выберите город",
            "Найдено несколько совпадений:", options, 0, False
        )
        if ok and chosen:
            self.select_place(results[options.index(chosen)])

    def select_place(self, place):
        self.current_place = {
            "name": place.get("name", ""),
            "country": place.get("country", ""),
            "latitude": place["latitude"],
            "longitude": place["longitude"],
        }
        self.city_name.setText(city_label(place))
        self.search.setText(place.get("name", ""))
        self.navigate(0)
        self.refresh_weather()

    def refresh_weather(self):
        if not self.current_place:
            self.search_city()
            return
        self.launch(
            self.api.forecast,
            self.update_weather,
            self.current_place["latitude"],
            self.current_place["longitude"],
        )

    def update_weather(self, data):
        self.weather_data = data
        current = data.get("current", {})
        description, icon = describe_code(current.get("weather_code", -1))

        self.hero_temp.setText(self.format_temp(current.get("temperature_2m")))
        self.condition.setText(description)
        self.hero_icon.setText(icon)
        self.metrics["Ощущается как"][0].setText(
            self.format_temp(current.get("apparent_temperature"))
        )
        self.metrics["Влажность"][0].setText(
            f"{current.get('relative_humidity_2m', '—')}%"
        )
        self.metrics["Ветер"][0].setText(
            f"{current.get('wind_speed_10m', '—')} км/ч"
        )
        self.metrics["Давление"][0].setText(
            f"{current.get('surface_pressure', '—')} гПа"
        )
        self.local_time.setText(
            f"Местное время: {current.get('time', '—').replace('T', '  ')}"
        )
        self.refresh_chart()
        self.refresh_forecast()
        self.status.setText(
            f"Обновлено: {datetime.now().strftime('%H:%M:%S')} "
            "· Источник: Open-Meteo"
        )

    def format_temp(self, value):
        if value is None:
            return "—"
        temperature = float(value)
        if self.unit == "°F":
            temperature = temperature * 9 / 5 + 32
        return f"{temperature:.0f}{self.unit}"

    def toggle_unit(self):
        self.unit = "°F" if self.unit == "°C" else "°C"
        self.storage.set_setting("unit", self.unit)
        self.unit_btn.setText(self.unit)
        self.settings_unit.blockSignals(True)
        self.settings_unit.setCurrentText(self.unit)
        self.settings_unit.blockSignals(False)
        if self.weather_data:
            self.update_weather(self.weather_data)

    def change_unit(self, unit):
        self.unit = unit
        self.storage.set_setting("unit", unit)
        self.unit_btn.setText(unit)
        if self.weather_data:
            self.update_weather(self.weather_data)

    def refresh_chart(self):
        hourly = self.weather_data.get("hourly", {})
        times = hourly.get("time", [])
        temperatures = hourly.get("temperature_2m", [])
        now = self.weather_data.get("current", {}).get("time", "")
        start = 0

        if now in times:
            start = times.index(now)
        elif now:
            now_hour = now[:13]
            start = next(
                (i for i, value in enumerate(times)
                 if value[:13] >= now_hour),
                0
            )

        subset_times = times[start:start + 24:3]
        subset_values = temperatures[start:start + 24:3]
        labels = [value[11:16] for value in subset_times]
        values = [
            self.convert_temp(value)
            for value in subset_values if value is not None
        ]
        self.chart.set_data(labels[:len(values)], values)

    def convert_temp(self, value):
        value = float(value)
        return value * 9 / 5 + 32 if self.unit == "°F" else value

    def refresh_forecast(self):
        while self.forecast_cards.count():
            item = self.forecast_cards.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        daily = self.weather_data.get("daily", {})
        days = daily.get("time", [])
        for index, day in enumerate(days):
            code = daily.get("weather_code", [0] * len(days))[index]
            description, icon = describe_code(code)
            date_obj = datetime.fromisoformat(day)
            label = date_obj.strftime("%d.%m · %a")
            high = self.format_temp(
                daily.get("temperature_2m_max", [None] * len(days))[index]
            )
            low = self.format_temp(
                daily.get("temperature_2m_min", [None] * len(days))[index]
            )
            rain = daily.get(
                "precipitation_probability_max", [0] * len(days)
            )[index]

            card = QFrame()
            card.setObjectName("GlassCard")
            row = QHBoxLayout(card)
            row.setContentsMargins(18, 12, 18, 12)

            day_label = QLabel(label)
            day_label.setMinimumWidth(115)
            icon_label = QLabel(icon)
            icon_label.setStyleSheet("font-size:25px;")
            icon_label.setMinimumWidth(48)
            description_label = QLabel(description)
            description_label.setObjectName("Muted")
            temperature_label = QLabel(f"{low}   /   {high}")
            temperature_label.setStyleSheet("font-weight:700;")
            rain_label = QLabel(f"Вероятность осадков: {rain}%")
            rain_label.setObjectName("Muted")

            row.addWidget(day_label)
            row.addWidget(icon_label)
            row.addWidget(description_label, 1)
            row.addWidget(temperature_label)
            row.addWidget(rain_label)
            self.forecast_cards.addWidget(card)

        self.forecast_cards.addStretch()

    def refresh_favorites(self):
        if not hasattr(self, "favorite_list"):
            return
        self.favorite_list.clear()
        for favorite in self.storage.favorites():
            item = QListWidgetItem(
                f"{favorite['name']} · {favorite['country']}"
            )
            item.setData(Qt.UserRole, dict(favorite))
            self.favorite_list.addItem(item)

    def add_current_favorite(self):
        if not self.current_place:
            QMessageBox.information(
                self, "Избранное", "Сначала найдите город."
            )
            return
        self.storage.add_favorite(self.current_place)
        self.refresh_favorites()
        self.status.setText("Город добавлен в избранное.")

    def open_favorite(self, item=None):
        item = item or self.favorite_list.currentItem()
        if not item:
            return
        favorite = item.data(Qt.UserRole)
        self.current_place = dict(favorite)
        self.city_name.setText(
            f"{favorite['name']}, {favorite['country']}"
        )
        self.search.setText(favorite["name"])
        self.navigate(0)
        self.refresh_weather()

    def remove_favorite(self):
        item = self.favorite_list.currentItem()
        if not item:
            return
        self.storage.remove_favorite(item.data(Qt.UserRole)["id"])
        self.refresh_favorites()

    def show_error(self, message):
        self.status.setText(
            "Не удалось загрузить данные. Проверьте подключение к интернету."
        )
        QMessageBox.warning(
            self,
            "Ошибка загрузки",
            "Не удалось получить данные погоды.\n\n"
            "Проверьте интернет-соединение и повторите попытку.\n\n"
            f"Подробности: {message[:350]}"
        )
