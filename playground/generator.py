"""
Generator — converts a natural language description into a PlaygroundSpec.
Uses Claude for NL descriptions; loads JSON directly for named templates.
"""

import json
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from schema import PlaygroundSpec

load_dotenv()

TEMPLATES_DIR = Path(__file__).parent / "templates"

SYSTEM_PROMPT = """You are a playground schema generator for an enterprise observability tool.
When given a description of a fictional enterprise, generate a JSON schema spec that defines
what databases and data that enterprise would realistically have.

Respond with ONLY valid JSON — no markdown, no explanation — matching this exact structure:

{
  "enterprise": "CompanyName",
  "description": "Brief description",
  "services": [
    {
      "type": "mongodb" | "postgres" | "mysql" | "redis",
      "name": "service-name",
      "port": 27017,
      "databases": [
        {
          "name": "db-name",
          "collections": [
            {
              "name": "collection-name",
              "count": 500,
              "fields": [
                {"name": "field_name", "type": "field_type"}
              ]
            }
          ]
        }
      ]
    }
  ]
}

Available field types:
  pii_name, pii_first_name, pii_last_name
  pii_email, pii_phone, pii_address, pii_ssn, pii_dob
  pii_card_number, pii_card_expiry, pii_card_cvv
  uuid, string, int, float, bool, timestamp
  medical_diagnosis, medical_medication, medical_provider
  financial_amount, financial_account, financial_routing
  company_name, job_title, department

Rules:
- Use 2-4 services maximum
- Use 100-1000 records per collection
- Include realistic sensitive data fields so the observer has something meaningful to discover
- Assign non-conflicting ports (MongoDB: 27020+, Postgres: 5433+, Redis: 6380+, MySQL: 3307+)
"""


def list_templates() -> list[str]:
    return [f.stem for f in TEMPLATES_DIR.glob("*.json")]


def load_template(name: str) -> PlaygroundSpec:
    path = TEMPLATES_DIR / f"{name}.json"
    if not path.exists():
        available = list_templates()
        raise ValueError(f"Template '{name}' not found. Available: {available}")
    with open(path) as f:
        return PlaygroundSpec(**json.load(f))


def generate_from_description(description: str) -> PlaygroundSpec:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError("ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key.")

    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": description}],
    )

    raw = message.content[0].text.strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"Claude returned invalid JSON: {e}\n\nRaw output:\n{raw}")

    return PlaygroundSpec(**data)


def generate(template: str | None = None, description: str | None = None) -> PlaygroundSpec:
    if template:
        return load_template(template)
    if description:
        return generate_from_description(description)
    raise ValueError("Provide either a template name or a description.")
