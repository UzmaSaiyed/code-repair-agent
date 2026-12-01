from config import get_setting


def retry_count(config: dict) -> int:
    return get_setting(config, "retries", 3)


def is_debug(config: dict) -> bool:
    return get_setting(config, "debug", True)
