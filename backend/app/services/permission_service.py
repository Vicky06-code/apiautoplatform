from sqlalchemy.orm import Session

from app.core.exceptions import BusinessException
from app.models.user import User
from app.repositories import rbac_repository

RESOURCES = ["project", "api", "case", "collection", "report", "hook", "scheduler"]
ACTIONS = ["read", "write", "delete", "execute"]
DEFAULT_ROLES = {
    "Admin": {(resource, action) for resource in RESOURCES for action in ACTIONS},
    "Tester": {
        (resource, action)
        for resource in ["project", "api", "case", "collection", "report", "hook", "scheduler"]
        for action in ["read", "write", "execute"]
    },
    "Viewer": {(resource, "read") for resource in RESOURCES},
}


class PermissionService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def check(self, user: User | None, resource: str, action: str) -> None:
        if user is None:
            return
        if user.is_superuser:
            return
        permissions = rbac_repository.list_user_permissions(self.db, user.id)
        if any(item.resource == resource and item.action == action for item in permissions):
            return
        raise BusinessException(message=f"Permission denied: {resource}:{action}", code=40301)


def init_default_rbac(db: Session) -> None:
    roles = {}
    for role_name in DEFAULT_ROLES:
        role = rbac_repository.get_role_by_name(db, role_name) or rbac_repository.create_role(db, role_name)
        roles[role_name] = role

    permissions = {}
    for resource in RESOURCES:
        for action in ACTIONS:
            permission = rbac_repository.get_permission(db, resource, action) or rbac_repository.create_permission(
                db,
                resource,
                action,
                f"{resource}:{action}",
            )
            permissions[(resource, action)] = permission

    for role_name, allowed in DEFAULT_ROLES.items():
        for key in allowed:
            rbac_repository.grant_permission(db, roles[role_name].id, permissions[key].id)
    db.commit()
