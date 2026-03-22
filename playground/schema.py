from pydantic import BaseModel
from typing import List, Literal, Optional


class FieldSpec(BaseModel):
    name: str
    type: str  # pii_name, pii_ssn, pii_email, pii_card_number, uuid, string, int, float, bool, etc.
    nullable: bool = False


class CollectionSpec(BaseModel):
    name: str
    count: int = 100
    fields: List[FieldSpec]


class DatabaseSpec(BaseModel):
    name: str
    collections: List[CollectionSpec]


class ServiceSpec(BaseModel):
    type: Literal["mongodb", "postgres", "mysql", "redis"]
    name: str
    port: int
    databases: List[DatabaseSpec]


class PlaygroundSpec(BaseModel):
    enterprise: str
    description: str
    services: List[ServiceSpec]
