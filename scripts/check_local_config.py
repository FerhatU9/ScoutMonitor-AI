"""Read-only local configuration inventory; never print secret values.

This intentionally does not authenticate, access networks, or modify files.
"""
from pathlib import Path

FIELDS = (
    "DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD",
    "GOOGLE_API_KEY", "GEMINI_MODEL", "SPORTMONKS_API_TOKEN",
    "OIDC_ISSUER", "OIDC_AUDIENCE", "OIDC_JWKS_URL",
    "SCOUTMONITOR_DOCKER_DB_PASSWORD",
    "SCOUTMONITOR_DATABASE_URL", "SCOUTMONITOR_PRIVATE_DATABASE_URL",
)

OPTIONAL = {
    "SPORTMONKS_API_TOKEN", "OIDC_ISSUER", "OIDC_AUDIENCE", "OIDC_JWKS_URL",
    "SCOUTMONITOR_DOCKER_DB_PASSWORD",
    "SCOUTMONITOR_DATABASE_URL", "SCOUTMONITOR_PRIVATE_DATABASE_URL",
}

PLACEHOLDER_PREFIXES = ("your_", "replace_", "example_", "<")
PLACEHOLDER_PARTS = ("identity-provider.example", "example.com", "example.test")


def inspect_config(path: Path) -> dict[str, str]:
    """Inventory configured field names without returning credential values."""
    if not path.is_file():
        return {key: "missing" for key in FIELDS}

    values: dict[str, str] = {}
    # Do not echo parsing errors or raw configuration lines.
    with path.open(encoding="utf-8-sig") as source:
        for line in source:
            clean = line.strip()
            if not clean or clean.startswith("#") or "=" not in clean:
                continue
            key, value = clean.split("=", 1)
            key = key.strip()
            if key not in FIELDS:
                continue
            value = value.strip()
            if value.startswith(("'", '"')) and value.endswith(value[0]):
                value = value[1:-1]
            values[key] = value

    result = {}
    for key in FIELDS:
        value = values.get(key, "")
        lowered = value.lower()
        if not value:
            result[key] = "missing"
        elif lowered.startswith(PLACEHOLDER_PREFIXES) or any(
            marker in lowered for marker in PLACEHOLDER_PARTS
        ):
            result[key] = "placeholder"
        else:
            result[key] = "present"
    return result


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    path = project_root / ".env"
    print("ScoutMonitor AI local configuration inventory (values never displayed)")
    print("Local .env:", "found" if path.is_file() else "missing")
    for key, state in inspect_config(path).items():
        suffix = " (optional)" if key in OPTIONAL else ""
        print(f"{key}: {state}{suffix}")
    print("Present means populated, NOT authenticated, reachable, or secure.")
    print("Do not paste .env contents or secret values into chat or GitHub.")


if __name__ == "__main__":
    main()
