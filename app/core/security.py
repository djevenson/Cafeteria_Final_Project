from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings


# ==========================================
# Configuration du hachage
# ===========================================

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


# ===========================================
# Hacher un mot de passe
# ==========================================

def hash_password(password: str) -> str:

    if len(password.encode("utf-8")) > 72:
        raise ValueError(
            "Le mot de passe dépasse la limite!"
        )

    return pwd_context.hash(password)


# ==========================================
# Vérifier un mot de  passe
# ===========================================

def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    if len(plain_password.encode("utf-8")) > 72:
        return False

    return pwd_context.verify(
        plain_password,
        hashed_password
    )


# ==========================================
# Créer un token JWT
# ==========================================

def create_access_token(
    user_id: int,
    expires_delta: timedelta | None = None
) -> str:
    now = datetime.now(timezone.utc)
    if expires_delta is None:
        expires_delta = timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    if expires_delta <= timedelta(0):
        raise ValueError(
            "La durée de validité doit être positive"
        )
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + expires_delta,
        "type": "access"
    }
    encoded_jwt = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


# ==========================================
# Vérifier un token JWT
# ======================================

def verify_access_token(token: str) -> int | None:

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY.get_secret_value(),
            algorithms=[settings.JWT_ALGORITHM],
            options={
                "require_exp": True,
                "require_iat": True,
                "require_sub": True,
            }
        )
        if payload.get("type") != "access":
            return None

        user_id = payload.get("sub")

        if (
            not isinstance(user_id, str)
            or not user_id.isdecimal()
        ):
            return None
        return int(user_id)
    except (JWTError, ValueError, TypeError):
        return None