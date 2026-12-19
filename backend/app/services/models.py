
from sqlalchemy import select, or_
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.content import (
    AIModel,
    AITool,
    ModelCapability,
    ModelHostingPlatform,
    ModelHostingOption
)


# -------------------------
# AI MODELS
# -------------------------

def get_models(
    db: Session,
    pricing_type: str | None = None,
    model_type: str | None = None,
    search: str | None = None,
    capability: str | None = None
):
    query = (
        select(AIModel)
        .options(
            joinedload(AIModel.provider),
            selectinload(AIModel.capabilities),
            selectinload(AIModel.hosting_options)
            .joinedload(ModelHostingOption.platform)
        )
        .where(AIModel.is_active.is_(True))
    )

    if pricing_type:
        if pricing_type == "free":
            query = query.where(
                AIModel.pricing_type.in_(["free", "freemium"])
            )
        elif pricing_type == "paid":
            query = query.where(
                AIModel.pricing_type == "paid"
            )
        elif pricing_type == "local":
            query = query.where(
                AIModel.hosting_options.any(
                    (ModelHostingOption.access_type == "local")
                    & (ModelHostingOption.is_available.is_(True))
                )
            )

    if model_type:
        query = query.where(AIModel.model_type == model_type)

    if capability:
        query = query.where(
            AIModel.capabilities.any(
                ModelCapability.slug == capability
            )
        )

    if search:
        query = query.where(
            or_(
                AIModel.name.ilike(f"%{search}%"),
                AIModel.description.ilike(f"%{search}%")
            )
        )

    return db.scalars(
        query.order_by(AIModel.name)
    ).unique().all()


def get_model_by_slug(db: Session, slug: str):
    return db.scalar(
        select(AIModel)
        .options(
            joinedload(AIModel.provider),
            selectinload(AIModel.capabilities),
            selectinload(AIModel.hosting_options)
            .joinedload(ModelHostingOption.platform)
        )
        .where(
            AIModel.slug == slug,
            AIModel.is_active.is_(True)
        )
    )


def get_model_by_id(db: Session, model_id):
    return db.scalar(
        select(AIModel)
        .options(
            joinedload(AIModel.provider),
            selectinload(AIModel.capabilities),
            selectinload(AIModel.hosting_options)
            .joinedload(ModelHostingOption.platform)
        )
        .where(
            AIModel.id == model_id,
            AIModel.is_active.is_(True)
        )
    )


# -------------------------
# AI TOOLS
# -------------------------

def get_tools(
    db: Session,
    pricing_type: str | None = None,
    tool_type: str | None = None,
    search: str | None = None
):
    query = (
        select(AITool)
        .options(joinedload(AITool.provider))
        .where(AITool.is_active.is_(True))
    )

    if pricing_type:
        query = query.where(AITool.pricing_type == pricing_type)

    if tool_type:
        query = query.where(AITool.tool_type == tool_type)

    if search:
        query = query.where(
            or_(
                AITool.name.ilike(f"%{search}%"),
                AITool.description.ilike(f"%{search}%")
            )
        )

    return db.scalars(
        query.order_by(AITool.name)
    ).unique().all()


def get_tool_by_slug(db: Session, slug: str):
    return db.scalar(
        select(AITool)
        .options(joinedload(AITool.provider))
        .where(
            AITool.slug == slug,
            AITool.is_active.is_(True)
        )
    )


def get_tool_by_id(db: Session, tool_id):
    return db.scalar(
        select(AITool).where(
            AITool.id == tool_id,
            AITool.is_active.is_(True)
        )
    )


# -------------------------
# HOSTING PLATFORMS
# -------------------------

def get_hosting_platforms(db: Session):
    query = (
        select(ModelHostingPlatform)
        .options(selectinload(ModelHostingPlatform.hosting_options))
        .order_by(ModelHostingPlatform.name)
    )

    return db.scalars(query).unique().all()


def get_hosting_platform_by_slug(db: Session, slug: str):
    return db.scalar(
        select(ModelHostingPlatform)
        .where(ModelHostingPlatform.slug == slug)
    )


def create_hosting_platform(
    db: Session,
    name: str,
    slug: str,
    website_url: str | None = None,
    documentation_url: str | None = None
):
    platform = ModelHostingPlatform(
        name=name,
        slug=slug,
        website_url=website_url,
        documentation_url=documentation_url
    )

    db.add(platform)
    db.flush()

    return platform


# -------------------------
# MODEL HOSTING OPTIONS
# -------------------------

def get_model_hosting_options(
    db: Session,
    model_id,
    available_only: bool = True
):
    query = (
        select(ModelHostingOption)
        .options(
            joinedload(ModelHostingOption.platform),
            joinedload(ModelHostingOption.model)
        )
        .where(ModelHostingOption.model_id == model_id)
    )

    if available_only:
        query = query.where(
            ModelHostingOption.is_available.is_(True)
        )

    return db.scalars(
        query.order_by(ModelHostingOption.access_type)
    ).unique().all()


def get_hosting_option_by_id(db: Session, option_id):
    return db.scalar(
        select(ModelHostingOption)
        .options(
            joinedload(ModelHostingOption.platform),
            joinedload(ModelHostingOption.model)
        )
        .where(ModelHostingOption.id == option_id)
    )


def create_model_hosting_option(
    db: Session,
    model_id,
    platform_id,
    access_type: str,
    model_identifier: str | None = None,
    endpoint_url: str | None = None,
    pricing_url: str | None = None,
    is_available: bool = True,
    notes: str | None = None
):
    option = ModelHostingOption(
        model_id=model_id,
        platform_id=platform_id,
        access_type=access_type,
        model_identifier=model_identifier,
        endpoint_url=endpoint_url,
        pricing_url=pricing_url,
        is_available=is_available,
        notes=notes
    )

    db.add(option)
    db.flush()

    return option
