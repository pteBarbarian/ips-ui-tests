import allure
from playwright.sync_api import Page, expect

from ui_tests.constants import IPS_ORIGIN, NO_READING, GlucoseLabel


class DashboardPage:
    def __init__(self, page: Page):
        self.page = page
        main = page.get_by_role("main")
        self.pump = main.get_by_placeholder("например, student_ivanov", exact=True)
        self.apply = main.get_by_role("button", name="Применить", exact=True)
        card = main.get_by_role("region", name="Текущий уровень глюкозы")
        self.reading = card.locator(".glucose-value")
        self.label = card.locator(".glucose-level-label")
        panel = page.get_by_role("complementary")
        self.entry = panel.get_by_role("textbox", name="Значение глюкозы")
        self.send = panel.get_by_role("button", name="Отправить", exact=True)
        self.invalid_number = panel.get_by_text("Введите корректное число", exact=True)

    @allure.step("Открыть панель управления IPS")
    def open(self) -> None:
        self.page.goto(f"{IPS_ORIGIN}/dashboard", wait_until="domcontentloaded")
        expect(self.pump, "Не появилось поле «Название помпы»").to_be_visible()

    @allure.step("Применить ID {pump_id} и дождаться ответа этой помпы")
    def select_pump(self, pump_id: str) -> None:
        previous = self.pump.input_value()
        self.pump.fill(pump_id)
        with self.page.expect_response(f"**/pumps/{pump_id}/status") as status:
            self.apply.click()
        response = status.value
        assert response.ok, f"Статус помпы {pump_id} вернул HTTP {response.status}"
        response.finished()

        # Карточка и меню опрашивают IPS независимо. Завершаем старые запросы
        # до проверки состояния и до отправки первого измерения.
        for request in self.page.requests():
            if request.url.endswith(f"/pumps/{previous}/status"):
                old = request.response()
                if old:
                    old.finished()

        expect(self.apply, f"ID {pump_id} остался неприменённым").to_be_disabled()
        expect(self.pump, f"Выбрана другая помпа вместо {pump_id}").to_have_value(pump_id)

    @allure.step("Убедиться, что у помпы {pump_id} ещё нет измерений")
    def expect_new_pump(self, pump_id: str) -> None:
        expect(self.reading, f"У {pump_id} не видна карточка глюкозы").to_be_visible()
        expect(self.reading, f"У новой помпы {pump_id} ожидалось «{NO_READING}»").to_have_text(
            NO_READING
        )

    @allure.step("Ввести «{value}» в Devpanel и нажать «Отправить»")
    def send_glucose(self, value: str) -> None:
        self.entry.fill(value)
        self.send.click()

    @allure.step("Проверить значение {value} и уровень «{label}» в карточке")
    def expect_reading(self, value: str, label: GlucoseLabel) -> None:
        expect(self.reading, f"После ввода {value} показание не видно").to_be_visible()
        expect(self.reading, f"В карточке ожидалось ровно {value}").to_have_text(value)
        expect(self.label, f"Для {value} не видна подпись уровня").to_be_visible()
        expect(self.label, f"Для {value} ожидался уровень «{label}»").to_have_text(label.value)

    @allure.step(f"Проверить ошибку пустого ввода и сохранение «{NO_READING}»")
    def expect_empty_rejected(self) -> None:
        expect(self.invalid_number, "Devpanel не сообщил о пустом вводе").to_be_visible()
        expect(self.reading, "После пустого ввода пропала карточка").to_be_visible()
        expect(self.reading, "Пустая строка изменила показание").to_have_text(NO_READING)
