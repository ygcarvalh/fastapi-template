from fastapi import APIRouter

from app.api.v1.routes import (
    attachments,
    audit,
    auth,
    features,
    items,
    notes,
    requests,
    roles,
    users,
)

api_router = APIRouter()

api_router.include_router(auth.public_router)
api_router.include_router(users.public_router)

api_router.include_router(auth.private_router)
api_router.include_router(features.private_router)
api_router.include_router(users.private_router)
api_router.include_router(roles.private_router)
api_router.include_router(roles.permissions_router)
api_router.include_router(items.private_router)
api_router.include_router(notes.private_router)
api_router.include_router(attachments.item_attachments_router)
api_router.include_router(attachments.attachments_router)
api_router.include_router(requests.private_router)
api_router.include_router(audit.private_router)
