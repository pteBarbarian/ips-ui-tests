import allure
from playwright.sync_api import Page, expect

from ui_tests.constants import IPS_ORIGIN, NO_READING


class DashboardPage:
    def __init__(self, page: Page):
        self.page = page
        main = page.get_by_role("main")
        self.pump = main.get_by_placeholder("например, student_ivanov", exact=True)
        self.apply = main.get_by_role("button", name="Применить", exact=True)
        card = main.get_by_role("region", name="Текущий уровень глюкозы")
        self.reading = card.locator(".glucose-value")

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
