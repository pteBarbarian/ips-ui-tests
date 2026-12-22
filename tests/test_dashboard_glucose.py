import allure
import pytest

from ui_tests.constants import HIGH_GLUCOSE_LIMIT, LOW_GLUCOSE_LIMIT, GlucoseLabel
from ui_tests.pages.dashboard_page import DashboardPage


@allure.title("После ввода {value} карточка показывает {value} и уровень «{label}»")
@pytest.mark.parametrize(
    "value, label",
    [
        pytest.param("4.4", GlucoseLabel.LOW, id="below-low-4.4"),
        pytest.param(LOW_GLUCOSE_LIMIT, GlucoseLabel.LOW, id="at-low-4.5"),
        pytest.param("4.6", GlucoseLabel.NORMAL, id="above-low-4.6"),
        pytest.param("9.9", GlucoseLabel.NORMAL, id="below-high-9.9"),
        pytest.param(HIGH_GLUCOSE_LIMIT, GlucoseLabel.HIGH, id="at-high-10.0"),
        pytest.param("10.1", GlucoseLabel.HIGH, id="above-high-10.1"),
    ],
)
def test_glucose_card(
    dashboard: DashboardPage, pump_id: str, value: str, label: GlucoseLabel
) -> None:
    dashboard.select_pump(pump_id)
    dashboard.expect_new_pump(pump_id)

    dashboard.send_glucose(value)
    dashboard.expect_reading(value, label)


@allure.title("Пустой ввод вызывает ошибку «Введите корректное число» и оставляет карточку пустой")
def test_empty_glucose(dashboard: DashboardPage, pump_id: str) -> None:
    dashboard.select_pump(pump_id)
    dashboard.expect_new_pump(pump_id)

    dashboard.send_glucose("")
    dashboard.expect_empty_rejected()
