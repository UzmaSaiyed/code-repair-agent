def get_setting(config: dict, key: str, default):
    return config.get(key) or default
