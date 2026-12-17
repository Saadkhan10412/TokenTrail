
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.database import get_db
from app.utils.dependencies import get_current_user
from app.models.content import AIModel, AITool, ModelHostingOption
from app.models.users import ModelBookmark, ToolBookmark
from app.schemas.model import (
    ModelResponse,
    ToolResponse,
    HostingPlatformResponse,
    ModelHostingOptionResponse
)
from app.services.models import (
    get_models,
    get_model_by_id,
    get_model_by_slug,
    get_tools,
    get_tool_by_id,
    get_tool_by_slug,
    get_hosting_platforms,
    get_model_hosting_options
)


router = APIRouter(
    prefix="/explore",
    tags=["Explore AI"]
)


# -------------------------
# AI MODELS
# -------------------------

@router.get("/models", response_model=list[ModelResponse])
def list_models(
    pricing_type: str | None = Query(default=None),
    model_type: str | None = Query(default=None),
    capability: str | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db)
):
    if pricing_type and pricing_type not in [
        "free", "freemium", "paid", "local"
    ]:
        raise HTTPException(400, "Invalid pricing type")

    return get_models(
        db=db,
        pricing_type=pricing_type,
        model_type=model_type,
        search=search,
        capability=capability
    )


@router.get("/models/{slug}", response_model=ModelResponse)
def model_details(
    slug: str,
    db: Session = Depends(get_db)
):
    model = get_model_by_slug(db, slug)

    if not model:
        raise HTTPException(404, "Model not found")

    return model


@router.get(
    "/models/{model_id}/hosting-options",
    response_model=list[ModelHostingOptionResponse]
)
def model_hosting_options(
    model_id: UUID,
    db: Session = Depends(get_db)
):
    model = get_model_by_id(db, model_id)

    if not model:
        raise HTTPException(404, "Model not found")

    return get_model_hosting_options(db, model_id)


# -------------------------
# HOSTING PLATFORMS
# -------------------------

@router.get(
    "/hosting-platforms",
    response_model=list[HostingPlatformResponse]
)
def list_hosting_platforms(
    db: Session = Depends(get_db)
):
    return get_hosting_platforms(db)


# -------------------------
# AI TOOLS
# -------------------------

@router.get("/tools", response_model=list[ToolResponse])
def list_tools(
    pricing_type: str | None = Query(default=None),
    tool_type: str | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db)
):
    if pricing_type and pricing_type not in [
        "free", "freemium", "paid"
    ]:
        raise HTTPException(400, "Invalid pricing type")

    return get_tools(db, pricing_type, tool_type, search)


@router.get("/tools/{slug}", response_model=ToolResponse)
def tool_details(
    slug: str,
    db: Session = Depends(get_db)
):
    tool = get_tool_by_slug(db, slug)

    if not tool:
        raise HTTPException(404, "Tool not found")

    return tool


# -------------------------
# MODEL BOOKMARKS
# -------------------------

@router.post("/models/{model_id}/bookmark")
def bookmark_model(
    model_id: UUID,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    model = get_model_by_id(db, model_id)

    if not model:
        raise HTTPException(404, "Model not found")

    existing = db.scalar(
        select(ModelBookmark).where(
            ModelBookmark.user_id == user["id"],
            ModelBookmark.model_id == model_id
        )
    )

    if existing:
        return {"message": "Model already bookmarked"}

    db.add(ModelBookmark(
        user_id=user["id"],
        model_id=model_id
    ))

    db.commit()

    return {"message": "Model bookmarked successfully"}


@router.delete("/models/{model_id}/bookmark")
def remove_model_bookmark(
    model_id: UUID,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    bookmark = db.scalar(
        select(ModelBookmark).where(
            ModelBookmark.user_id == user["id"],
            ModelBookmark.model_id == model_id
        )
    )

    if not bookmark:
        raise HTTPException(404, "Bookmark not found")

    db.delete(bookmark)
    db.commit()

    return {"message": "Model bookmark removed"}


@router.get("/bookmarks/models", response_model=list[ModelResponse])
def get_bookmarked_models(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.scalars(
        select(AIModel)
        .join(ModelBookmark, ModelBookmark.model_id == AIModel.id)
        .options(
            joinedload(AIModel.provider),
            selectinload(AIModel.capabilities),
            selectinload(AIModel.hosting_options)
            .joinedload(ModelHostingOption.platform)
        )
        .where(ModelBookmark.user_id == user["id"])
        .order_by(ModelBookmark.created_at.desc())
    ).unique().all()


# -------------------------
# TOOL BOOKMARKS
# -------------------------

@router.post("/tools/{tool_id}/bookmark")
def bookmark_tool(
    tool_id: UUID,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    tool = get_tool_by_id(db, tool_id)

    if not tool:
        raise HTTPException(404, "Tool not found")

    existing = db.scalar(
        select(ToolBookmark).where(
            ToolBookmark.user_id == user["id"],
            ToolBookmark.tool_id == tool_id
        )
    )

    if existing:
        return {"message": "Tool already bookmarked"}

    db.add(ToolBookmark(
        user_id=user["id"],
        tool_id=tool_id
    ))

    db.commit()

    return {"message": "Tool bookmarked successfully"}


@router.delete("/tools/{tool_id}/bookmark")
def remove_tool_bookmark(
    tool_id: UUID,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    bookmark = db.scalar(
        select(ToolBookmark).where(
            ToolBookmark.user_id == user["id"],
            ToolBookmark.tool_id == tool_id
        )
    )

    if not bookmark:
        raise HTTPException(404, "Bookmark not found")

    db.delete(bookmark)
    db.commit()

    return {"message": "Tool bookmark removed"}


@router.get("/bookmarks/tools", response_model=list[ToolResponse])
def get_bookmarked_tools(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.scalars(
        select(AITool)
        .join(ToolBookmark, ToolBookmark.tool_id == AITool.id)
        .options(joinedload(AITool.provider))
        .where(ToolBookmark.user_id == user["id"])
        .order_by(ToolBookmark.created_at.desc())
    ).unique().all()
