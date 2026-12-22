import allure
import pytest

from ui_tests.constants import (
    HIGH_GLUCOSE_LIMIT,
    LOW_GLUCOSE_LIMIT,
    NORMAL_GLUCOSE,
    GlucoseLabel,
)
from ui_tests.pages.dashboard_page import DashboardPage


@allure.title("Измерение на пороге {value} увеличивает счётчик тревог ровно на один")
@pytest.mark.parametrize(
    "value",
    [
        pytest.param(LOW_GLUCOSE_LIMIT, id="low-threshold"),
        pytest.param(HIGH_GLUCOSE_LIMIT, id="high-threshold"),
    ],
)
def test_one_alert_at_limit(dashboard: DashboardPage, pump_id: str, value: str) -> None:
    dashboard.select_pump(pump_id)
    dashboard.expect_new_pump(pump_id)
    before = dashboard.alert_count()

    dashboard.send_glucose(value)
    dashboard.expect_alert_count(before + 1, value)


@allure.title(
    f"На одной помпе измерения {LOW_GLUCOSE_LIMIT} и {HIGH_GLUCOSE_LIMIT} "
    "изменяют счётчик тревог с 0 до 1 и затем до 2"
)
def test_alerts_accumulate(dashboard: DashboardPage, pump_id: str) -> None:
    dashboard.select_pump(pump_id)
    dashboard.expect_new_pump(pump_id)
    before = dashboard.alert_count()
    assert before == 0, f"У новой помпы {pump_id} уже есть тревоги ({before})"

    dashboard.send_glucose(LOW_GLUCOSE_LIMIT)
    dashboard.expect_alert_count(1, LOW_GLUCOSE_LIMIT)

    dashboard.send_glucose(HIGH_GLUCOSE_LIMIT)
    dashboard.expect_alert_count(2, HIGH_GLUCOSE_LIMIT)


@allure.title(f"После {NORMAL_GLUCOSE} на новой помпе счётчик остаётся нулевым и тревог нет")
def test_normal_glucose_without_alerts(dashboard: DashboardPage, pump_id: str) -> None:
    dashboard.select_pump(pump_id)
    dashboard.expect_new_pump(pump_id)
    before = dashboard.alert_count()
    assert before == 0, f"У новой помпы {pump_id} уже есть тревоги ({before})"

    dashboard.send_glucose(NORMAL_GLUCOSE)
    dashboard.expect_reading(NORMAL_GLUCOSE, GlucoseLabel.NORMAL)
    dashboard.expect_empty_alerts(pump_id, NORMAL_GLUCOSE)
    after = dashboard.alert_count()
    assert after == before, f"После {NORMAL_GLUCOSE} было {before} тревог, стало {after}"
