
from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field


# -------------------------
# PROVIDER
# -------------------------

class ProviderResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    website_url: str | None
    logo_url: str | None

    model_config = {"from_attributes": True}


# -------------------------
# CAPABILITY
# -------------------------

class CapabilityResponse(BaseModel):
    id: UUID
    name: str
    slug: str

    model_config = {"from_attributes": True}


# -------------------------
# HOSTING PLATFORM
# -------------------------

class HostingPlatformResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    website_url: str | None
    documentation_url: str | None

    model_config = {"from_attributes": True}


# -------------------------
# MODEL HOSTING OPTION
# -------------------------

class ModelHostingOptionResponse(BaseModel):
    id: UUID
    platform: HostingPlatformResponse
    access_type: str
    model_identifier: str | None
    endpoint_url: str | None
    pricing_url: str | None
    is_available: bool
    notes: str | None
    last_verified_at: datetime | None

    model_config = {"from_attributes": True}


# -------------------------
# AI MODEL
# -------------------------

class ModelResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: str | None
    model_type: str | None
    pricing_type: str
    website_url: str | None
    documentation_url: str | None
    release_date: date | None
    context_window: int | None
    is_open_source: bool
    provider: ProviderResponse | None
    capabilities: list[CapabilityResponse] = Field(default_factory=list)
    hosting_options: list[ModelHostingOptionResponse] = Field(
        default_factory=list
    )

    model_config = {"from_attributes": True}


# -------------------------
# AI TOOL
# -------------------------

class ToolResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: str | None
    tool_type: str | None
    pricing_type: str
    website_url: str | None
    logo_url: str | None
    provider: ProviderResponse | None

    model_config = {"from_attributes": True}
