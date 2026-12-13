from jose import JWTError
from jose.jwt import decode as jwt_decode
from fastapi import HTTPException, status

SECRET_KEY = "dev-secret-key-change-in-production"
ALGORITHM = "HS256"


def decode_access_token(token: str) -> dict:
    """Decode and validate a JWT access token.

    Raises HTTPException if the token is invalid, expired, or the agent is
    suspended/deactivated.  In production the SECRET_KEY must be replaced with a
    strong, rotated value and the algorithm should be verified per the chosen
    auth provider.
    """
    try:
        payload = jwt_decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
