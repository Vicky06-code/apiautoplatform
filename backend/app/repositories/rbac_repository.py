from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.rbac import Permission, Role, RolePermission, UserRole


def get_role_by_name(db: Session, name: str) -> Role | None:
    return db.scalar(select(Role).where(Role.name == name))


def get_permission(db: Session, resource: str, action: str) -> Permission | None:
    return db.scalar(select(Permission).where(Permission.resource == resource, Permission.action == action))


def list_user_permissions(db: Session, user_id: int) -> list[Permission]:
    stmt = (
        select(Permission)
        .join(RolePermission, RolePermission.permission_id == Permission.id)
        .join(UserRole, UserRole.role_id == RolePermission.role_id)
        .where(UserRole.user_id == user_id)
    )
    return list(db.scalars(stmt).all())


def create_role(db: Session, name: str, description: str | None = None) -> Role:
    role = Role(name=name, description=description)
    db.add(role)
    db.flush()
    return role


def create_permission(db: Session, resource: str, action: str, description: str | None = None) -> Permission:
    permission = Permission(resource=resource, action=action, description=description)
    db.add(permission)
    db.flush()
    return permission


def grant_permission(db: Session, role_id: int, permission_id: int) -> None:
    exists = db.scalar(
        select(RolePermission).where(
            RolePermission.role_id == role_id,
            RolePermission.permission_id == permission_id,
        )
    )
    if exists is None:
        db.add(RolePermission(role_id=role_id, permission_id=permission_id))


def assign_role(db: Session, user_id: int, role_id: int) -> None:
    exists = db.scalar(select(UserRole).where(UserRole.user_id == user_id, UserRole.role_id == role_id))
    if exists is None:
        db.add(UserRole(user_id=user_id, role_id=role_id))
