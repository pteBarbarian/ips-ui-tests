from enum import StrEnum

IPS_ORIGIN = "https://ips.alexgallax-edu.ru"
UI_TIMEOUT_MS = 15_000
NAVIGATION_TIMEOUT_MS = 25_000
NO_READING = "--"

LOW_GLUCOSE_LIMIT = "4.5"
HIGH_GLUCOSE_LIMIT = "10.0"
NORMAL_GLUCOSE = "6.2"


class GlucoseLabel(StrEnum):
    LOW = "Низкий"
    NORMAL = "Норма"
    HIGH = "Высокий"
