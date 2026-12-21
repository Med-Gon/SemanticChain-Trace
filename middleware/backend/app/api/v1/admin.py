from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...core.models import User, Role, Permission
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter()

class PermissionSchema(BaseModel):
    id: int
    name: str
    description: Optional[str]

    class Config:
        from_attributes = True

class RoleSchema(BaseModel):
    id: Optional[int] = None
    name: str
    description: Optional[str]
    permissions: List[PermissionSchema] = []

    class Config:
        from_attributes = True

@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    user_count = db.query(User).count()
    role_count = db.query(Role).count()
    # For now, let's assume we'll have 'Lots' soon
    return {
        "users": user_count,
        "roles": role_count,
        "lots": 0, # To be implemented in next module
        "compliance": "98%"
    }

class UserSchema(BaseModel):
    id: int
    email: str
    full_name: str
    is_active: bool
    roles: List[RoleSchema]

    class Config:
        from_attributes = True

@router.get("/users", response_model=List[UserSchema])
def get_users(db: Session = Depends(get_db)):
    return db.query(User).all()

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    role_ids: List[int]

@router.post("/users", response_model=UserSchema)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    from ...core.auth import get_password_hash
    
    # Check if user exists
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="L'email existe déjà")
    
    new_user = User(
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        full_name=user_data.full_name
    )
    
    # Add roles
    if user_data.role_ids:
        roles = db.query(Role).filter(Role.id.in_(user_data.role_ids)).all()
        new_user.roles = roles
        
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    db.delete(user)
    db.commit()
    return {"message": "Utilisateur supprimé"}

@router.put("/users/{user_id}", response_model=UserSchema)
def update_user(user_id: int, user_data: UserCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    user.email = user_data.email
    user.full_name = user_data.full_name
    if user_data.password:
        from ...core.auth import get_password_hash
        user.hashed_password = get_password_hash(user_data.password)
    
    if user_data.role_ids:
        roles = db.query(Role).filter(Role.id.in_(user_data.role_ids)).all()
        user.roles = roles
        
    db.commit()
    db.refresh(user)
    return user

@router.get("/permissions", response_model=List[PermissionSchema])
def get_permissions(db: Session = Depends(get_db)):
    return db.query(Permission).all()

@router.get("/roles", response_model=List[RoleSchema])
def get_roles(db: Session = Depends(get_db)):
    return db.query(Role).all()

class RoleUpdate(BaseModel):
    name: str
    description: Optional[str]
    permission_ids: List[int] = []

@router.post("/roles", response_model=RoleSchema)
def create_role(role_data: RoleUpdate, db: Session = Depends(get_db)):
    db_role = Role(name=role_data.name, description=role_data.description)
    if role_data.permission_ids:
        perms = db.query(Permission).filter(Permission.id.in_(role_data.permission_ids)).all()
        db_role.permissions = perms
    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    return db_role

@router.put("/roles/{role_id}", response_model=RoleSchema)
def update_role(role_id: int, role_data: RoleUpdate, db: Session = Depends(get_db)):
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Rôle non trouvé")
    
    role.name = role_data.name
    role.description = role_data.description
    
    if role_data.permission_ids is not None:
        perms = db.query(Permission).filter(Permission.id.in_(role_data.permission_ids)).all()
        role.permissions = perms
        
    db.commit()
    db.refresh(role)
    return role

@router.delete("/roles/{role_id}")
def delete_role(role_id: int, db: Session = Depends(get_db)):
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Rôle non trouvé")
    db.delete(role)
    db.commit()
    return {"message": "Rôle supprimé"}
