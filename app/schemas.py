from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProviderBase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=60)
    location: str = Field(min_length=1, max_length=120)
    rate: str = Field(min_length=1, max_length=60)
    bio: str | None = None
    whatsapp: str = Field(min_length=6, max_length=40)
    approved: bool = False


class ProviderCreate(ProviderBase):
    pass


class ProviderRead(ProviderBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class ServiceRequestCreate(BaseModel):
    provider_id: int | None = None
    client_name: str = Field(min_length=1, max_length=120)
    client_contact: str = Field(min_length=3, max_length=120)
    message: str = Field(min_length=1)


class ServiceRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    provider_id: int | None
    client_name: str
    client_contact: str
    message: str
    created_at: datetime