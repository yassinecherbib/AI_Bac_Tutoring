from fastapi import APIRouter, Depends, HTTPException, status

from app.database import get_db, USER_SAFE_SELECT
from app.schemas.user import (
    UserRegister,
    UserLogin,
    TokenRefresh,
    AuthTokens,
    UserResponse,
)
from app.utils.auth import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
)

router = APIRouter()
LOGIN_SELECT = f"{USER_SAFE_SELECT},password_hash"


def _to_user_response(user: dict) -> UserResponse:
    return UserResponse(
        id=user["id"],
        email=user["email"],
        full_name=user["full_name"],
        role=user["role"],
        preferred_lang=user["preferred_lang"],
        created_at=user["created_at"],
    )


def _issue_auth_tokens(user: dict) -> AuthTokens:
    token_data = {"sub": user["id"], "role": user["role"]}
    return AuthTokens(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
        user=_to_user_response(user),
    )


@router.post("/register", response_model=AuthTokens, status_code=201)
async def register(data: UserRegister, db=Depends(get_db)):
    """Register a new student account."""
    # Check if email already exists
    existing = db.table("users").select("id").eq("email", data.email).execute()
    if existing.data:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cet email est déjà utilisé",
        )

    # Create user
    user_data = {
        "email": data.email,
        "password_hash": hash_password(data.password),
        "full_name": data.full_name,
        "role": "STUDENT",
        "preferred_lang": "FR",
    }

    result = (
        db.table("users")
        .insert(user_data, columns="id,email,full_name,role,preferred_lang,created_at")
        .execute()
    )
    user = result.data[0]

    return _issue_auth_tokens(user)


@router.post("/login", response_model=AuthTokens)
async def login(data: UserLogin, db=Depends(get_db)):
    """Login with email and password."""
    result = db.table("users").select(LOGIN_SELECT).eq("email", data.email).execute()

    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
        )

    user = result.data[0]

    if not verify_password(data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
        )

    return _issue_auth_tokens(user)


@router.post("/refresh", response_model=AuthTokens)
async def refresh_token(data: TokenRefresh, db=Depends(get_db)):
    """Refresh access token using a valid refresh token."""
    payload = decode_token(data.refresh_token)

    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de rafraîchissement invalide",
        )

    user_id = payload.get("sub")
    result = (
        db.table("users").select(USER_SAFE_SELECT).eq("id", user_id).execute()
    )

    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur non trouvé",
        )

    user = result.data[0]
    return _issue_auth_tokens(user)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current authenticated user profile."""
    return _to_user_response(current_user)
