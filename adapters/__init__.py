from .json_api import JsonApiAdapter
from .html_scrape import HtmlScrapeAdapter
from .workday import WorkdayAdapter
from .greenhouse import GreenhouseAdapter

REGISTRY = {
    "json_api": JsonApiAdapter,
    "html_scrape": HtmlScrapeAdapter,
    "workday": WorkdayAdapter,
    "greenhouse": GreenhouseAdapter,
}


def get_adapter(config: dict):
    adapter_type = config.get("type")
    if adapter_type not in REGISTRY:
        raise ValueError(f"Unknown adapter type '{adapter_type}' for company '{config.get('name')}'")
    return REGISTRY[adapter_type](config)
