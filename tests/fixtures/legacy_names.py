"""Historical product names used only by tests that prove they are not read."""

LEGACY_CLI_NAME = "super-dev"
LEGACY_CONFIG_FILENAME = "super-dev.yaml"
LEGACY_STATE_DIR = ".super-dev"
LEGACY_ENV_PREFIX = "SUPER_DEV_"
LEGACY_SKILL_NAME = "super-dev"
LEGACY_SEEAI_SKILL_NAME = "super-dev-seeai"
LEGACY_SKILL_ALIAS = "super-dev-core"
LEGACY_AGENT_FILENAME = "super-dev-core.md"
LEGACY_API_HEADER = "X-Super-Dev-Key"
LEGACY_SIGNATURE_HEADER = "X-Super-Dev-Signature"
LEGACY_STORAGE_KEY = "superDevApiKey"
LEGACY_BROWSER_RUN_FORMAT = "super-dev-browser-run/v1"
LEGACY_FLOW_CONTRACT = "SUPER_DEV_FLOW_CONTRACT_V1"


HISTORICAL_INTEGRATIONS_PACKAGE = "super_dev.integrations"
HISTORICAL_INTEGRATIONS_FIXTURE_MODULE = "super_dev.integrations._rework02_baseline_fixture"
HISTORICAL_INTEGRATION_FILES = {
    "content": "super_dev/integrations/manager_content_mixin.py",
    "catalog": "super_dev/integrations/catalog_mixin.py",
    "manager": "super_dev/integrations/manager.py",
    "manifest": "super_dev/integrations/install_manifest.py",
}


def historical_skill_name(current_name: str) -> str:
    """Map current built-in names to the frozen renderer's historical inputs."""
    return {
        "fundev": LEGACY_SKILL_NAME,
        "fundev-seeai": LEGACY_SEEAI_SKILL_NAME,
    }[current_name]


def historical_render_text(current_text: str) -> str:
    """Reverse only the Fundev rename for byte comparison with frozen renderers."""
    replacements = (
        ("FUNDEV_", "SUPER_DEV_"),
        ("FUNDEV", "SUPER DEV"),
        ("Fundev", "Super Dev"),
        ("fundev", "super-dev"),
    )
    for current, historical in replacements:
        current_text = current_text.replace(current, historical)
    return current_text


def current_render_text(historical_text: str) -> str:
    """Normalize frozen producer output to current names without changing URLs."""
    import re

    protected: list[str] = []

    def protect_url(match: re.Match[str]) -> str:
        value = match.group(0)
        if not re.search(r"super[-_ ]?dev|superdev", value, re.I):
            return value
        token = f"@@HISTORICAL_URL_{len(protected)}@@"
        protected.append(value)
        return token

    text = re.sub(r"https?://[^\s<>()\"']+", protect_url, historical_text)
    for value in ("mixyoung/super-dev", "shangyankeji/super-dev"):
        if value in text:
            token = f"@@HISTORICAL_URL_{len(protected)}@@"
            protected.append(value)
            text = text.replace(value, token)
    replacements = (
        ("SUPER_DEV", "FUNDEV"),
        ("SUPERDEV", "FUNDEV"),
        ("SUPER DEV", "FUNDEV"),
        ("super-dev", "fundev"),
        ("superDev", "fundev"),
        ("superdev", "fundev"),
        ("Super-Dev", "Fundev"),
        ("Super Dev", "Fundev"),
        ("SuperDev", "Fundev"),
        ("super_dev", "fundev"),
    )
    for historical, current in replacements:
        text = text.replace(historical, current)
    for index, value in enumerate(protected):
        text = text.replace(f"@@HISTORICAL_URL_{index}@@", value)
    return text
