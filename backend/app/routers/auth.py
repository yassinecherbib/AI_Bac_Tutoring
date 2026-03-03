from fastapi import APIRouter, Depends, HTTPException, status

from app.database import get_db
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

    result = db.table("users").insert(user_data).execute()
    user = result.data[0]

    # Generate tokens
    token_data = {"sub": user["id"], "role": user["role"]}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return AuthTokens(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse(
            id=user["id"],
            email=user["email"],
            full_name=user["full_name"],
            role=user["role"],
            preferred_lang=user["preferred_lang"],
            created_at=user["created_at"],
        ),
    )


@router.post("/login", response_model=AuthTokens)
async def login(data: UserLogin, db=Depends(get_db)):
    """Login with email and password."""
    result = db.table("users").select("*").eq("email", data.email).execute()

    if not result.data:
        print(f"DEBUG: Login failed - User not found: {data.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
        )

    user = result.data[0]

    if not verify_password(data.password, user["password_hash"]):
        print(f"DEBUG: Login failed - Incorrect password for: {data.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
        )

    token_data = {"sub": user["id"], "role": user["role"]}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return AuthTokens(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse(
            id=user["id"],
            email=user["email"],
            full_name=user["full_name"],
            role=user["role"],
            preferred_lang=user["preferred_lang"],
            created_at=user["created_at"],
        ),
    )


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
    result = db.table("users").select("*").eq("id", user_id).execute()

    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur non trouvé",
        )

    user = result.data[0]
    token_data = {"sub": user["id"], "role": user["role"]}
    new_access = create_access_token(token_data)
    new_refresh = create_refresh_token(token_data)

    return AuthTokens(
        access_token=new_access,
        refresh_token=new_refresh,
        user=UserResponse(
            id=user["id"],
            email=user["email"],
            full_name=user["full_name"],
            role=user["role"],
            preferred_lang=user["preferred_lang"],
            created_at=user["created_at"],
        ),
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current authenticated user profile."""
    return UserResponse(
        id=current_user["id"],
        email=current_user["email"],
        full_name=current_user["full_name"],
        role=current_user["role"],
        preferred_lang=current_user["preferred_lang"],
        created_at=current_user["created_at"],
    )
