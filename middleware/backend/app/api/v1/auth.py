from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...core.models import User
from ...core.auth import verify_password, create_access_token
from pydantic import BaseModel

router = APIRouter()

class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/login")
def login(login_data: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.email})
    
    # Set cookie
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=1800, # 30 minutes
        samesite="lax",
        secure=False # Set to True in production with HTTPS
    )
    
    return {"message": "Connexion réussie", "user": {"email": user.email, "full_name": user.full_name}}

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Déconnexion réussie"}

@router.get("/me")
def get_me(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Non authentifié")
    
    # Normally we would decode JWT here to get the user
    # For now, let's just return a placeholder or implement basic decoding
    import jwt
    import os
    SECRET_KEY = os.getenv("SECRET_KEY", "yoursecretkeyhere")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    
    try:
        payload = jwt.decode(token.replace("Bearer ", ""), SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        user = db.query(User).filter(User.email == email).first()
        return user
    except Exception:
        raise HTTPException(status_code=401, detail="Token invalide")

def get_current_user(request: Request, db: Session = Depends(get_db)):
    """Dependency helper for getting the current authenticated user."""
    return get_me(request, db)
