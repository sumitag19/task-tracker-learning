import os
import logging
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

TENANT_ID = os.environ.get("TENANT_ID", "2f5153c8-388b-4699-b99a-83c37e76113d")
API_AUDIENCE = os.environ.get("API_AUDIENCE", "api://f8b9feaa-a665-4f22-a5fb-aad8c1965eb0")
ISSUER = f"https://sts.windows.net/{TENANT_ID}/"           # v1 token issuer
JWKS_URL = f"https://login.microsoftonline.com/{TENANT_ID}/discovery/keys"

logger = logging.getLogger(__name__)

bearer = HTTPBearer(auto_error=False)      # reads "Authorization: Bearer <token>"
jwks_client = jwt.PyJWKClient(JWKS_URL)    # downloads + caches Entra's public keys


def get_claims(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    if creds is None:
        raise HTTPException(status_code=401, detail="Missing bearer token",
                            headers={"WWW-Authenticate": "Bearer"})
    token = creds.credentials
    try:
        signing_key = jwks_client.get_signing_key_from_jwt(token)   # picks key by "kid"
        return jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            audience=API_AUDIENCE,
            issuer=ISSUER,
        )
    except jwt.PyJWTError as e:
        logger.warning("Token rejected: %s", e)        # e says WHICH check failed
        raise HTTPException(status_code=401, detail="Invalid token",
                            headers={"WWW-Authenticate": "Bearer"})


def require_role(role: str):
    def checker(claims: dict = Depends(get_claims)) -> dict:
        roles = claims.get("roles", [])            # [] if the token has no roles at all
        if role not in roles:
            logger.warning("Forbidden: app %s lacks role %s", claims.get("appid"), role)
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return role
    return checker    