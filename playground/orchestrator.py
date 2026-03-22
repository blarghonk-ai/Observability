"""
Orchestrator — generates a docker-compose.yml from a PlaygroundSpec
and manages container lifecycle.
"""

import subprocess
import time
from pathlib import Path

import yaml

from schema import PlaygroundSpec, ServiceSpec

GENERATED_DIR = Path(__file__).parent / "generated"
COMPOSE_FILE = GENERATED_DIR / "docker-compose.yml"

DB_CREDENTIALS = {
    "user": "obs_user",
    "password": "obs_password",
}


def _mongo_service(s: ServiceSpec) -> dict:
    return {
        "image": "mongo:7",
        "container_name": f"obs-{s.name}",
        "ports": [f"{s.port}:27017"],
        "networks": ["obs-playground"],
        "healthcheck": {
            "test": ["CMD", "mongosh", "--eval", "db.adminCommand('ping')"],
            "interval": "5s",
            "timeout": "5s",
            "retries": 12,
        },
    }


def _postgres_service(s: ServiceSpec) -> dict:
    db_name = s.databases[0].name if s.databases else "obsdb"
    return {
        "image": "postgres:16",
        "container_name": f"obs-{s.name}",
        "environment": {
            "POSTGRES_DB": db_name,
            "POSTGRES_USER": DB_CREDENTIALS["user"],
            "POSTGRES_PASSWORD": DB_CREDENTIALS["password"],
        },
        "ports": [f"{s.port}:5432"],
        "networks": ["obs-playground"],
        "healthcheck": {
            "test": ["CMD-SHELL", f"pg_isready -U {DB_CREDENTIALS['user']} -d {db_name}"],
            "interval": "5s",
            "timeout": "5s",
            "retries": 12,
        },
    }


def _mysql_service(s: ServiceSpec) -> dict:
    db_name = s.databases[0].name if s.databases else "obsdb"
    return {
        "image": "mysql:8",
        "container_name": f"obs-{s.name}",
        "environment": {
            "MYSQL_DATABASE": db_name,
            "MYSQL_USER": DB_CREDENTIALS["user"],
            "MYSQL_PASSWORD": DB_CREDENTIALS["password"],
            "MYSQL_ROOT_PASSWORD": "obs_root",
        },
        "ports": [f"{s.port}:3306"],
        "networks": ["obs-playground"],
        "healthcheck": {
            "test": ["CMD", "mysqladmin", "ping", "-h", "localhost"],
            "interval": "5s",
            "timeout": "5s",
            "retries": 12,
        },
    }


def _redis_service(s: ServiceSpec) -> dict:
    return {
        "image": "redis:7",
        "container_name": f"obs-{s.name}",
        "ports": [f"{s.port}:6379"],
        "networks": ["obs-playground"],
        "healthcheck": {
            "test": ["CMD", "redis-cli", "ping"],
            "interval": "5s",
            "timeout": "5s",
            "retries": 12,
        },
    }


SERVICE_BUILDERS = {
    "mongodb": _mongo_service,
    "postgres": _postgres_service,
    "mysql": _mysql_service,
    "redis": _redis_service,
}


def build_compose(spec: PlaygroundSpec) -> dict:
    services = {}
    for s in spec.services:
        builder = SERVICE_BUILDERS.get(s.type)
        if builder:
            services[s.name] = builder(s)

    return {
        "services": services,
        "networks": {"obs-playground": {"driver": "bridge"}},
    }


def write_compose(spec: PlaygroundSpec) -> Path:
    GENERATED_DIR.mkdir(exist_ok=True)
    compose = build_compose(spec)
    with open(COMPOSE_FILE, "w") as f:
        yaml.dump(compose, f, default_flow_style=False)
    return COMPOSE_FILE


def start(spec: PlaygroundSpec) -> None:
    write_compose(spec)
    subprocess.run(
        ["docker", "compose", "-f", str(COMPOSE_FILE), "up", "-d"],
        check=True,
    )


def wait_healthy(spec: PlaygroundSpec, timeout: int = 60) -> None:
    container_names = [f"obs-{s.name}" for s in spec.services if s.type != "redis"]
    deadline = time.time() + timeout

    while time.time() < deadline:
        all_healthy = True
        for name in container_names:
            result = subprocess.run(
                ["docker", "inspect", "--format", "{{.State.Health.Status}}", name],
                capture_output=True,
                text=True,
            )
            status = result.stdout.strip()
            if status != "healthy":
                all_healthy = False
                break
        if all_healthy:
            return
        time.sleep(3)

    raise TimeoutError(f"Containers not healthy after {timeout}s. Check: docker compose logs")


def teardown() -> None:
    if not COMPOSE_FILE.exists():
        raise FileNotFoundError("No active playground found. Nothing to tear down.")
    subprocess.run(
        ["docker", "compose", "-f", str(COMPOSE_FILE), "down", "-v"],
        check=True,
    )
    COMPOSE_FILE.unlink(missing_ok=True)


def connection_strings(spec: PlaygroundSpec) -> dict[str, str]:
    strings = {}
    for s in spec.services:
        if s.type == "mongodb":
            strings[s.name] = f"mongodb://localhost:{s.port}"
        elif s.type == "postgres":
            db = s.databases[0].name if s.databases else "obsdb"
            strings[s.name] = (
                f"postgresql://{DB_CREDENTIALS['user']}:{DB_CREDENTIALS['password']}"
                f"@localhost:{s.port}/{db}"
            )
        elif s.type == "mysql":
            db = s.databases[0].name if s.databases else "obsdb"
            strings[s.name] = (
                f"mysql://{DB_CREDENTIALS['user']}:{DB_CREDENTIALS['password']}"
                f"@localhost:{s.port}/{db}"
            )
        elif s.type == "redis":
            strings[s.name] = f"redis://localhost:{s.port}"
    return strings
