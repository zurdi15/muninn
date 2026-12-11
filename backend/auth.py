"""OpenID Connect login backed by a signed session cookie.

Auth is optional: it is enforced only when ``OIDC_ISSUER`` is set, so local
development keeps working without an identity provider.
"""

import logging

from authlib.integrations.starlette_client import OAuth, OAuthError
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from .config import Settings, get_settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["auth"])
oauth = OAuth()


def register_provider(settings: Settings) -> None:
    """Register the OIDC client; discovery happens lazily on the first login."""
    oauth.register(
        name="sso",
        client_id=settings.oidc_client_id,
        client_secret=settings.oidc_client_secret,
        server_metadata_url=f"{settings.oidc_issuer.rstrip('/')}/.well-known/openid-configuration",
        client_kwargs={"scope": "openid profile email", "code_challenge_method": "S256"},
    )


def require_user(request: Request) -> None:
    """Reject requests without a session when auth is enabled."""
    if get_settings().auth_enabled and not request.session.get("user"):
        raise HTTPException(status_code=401, detail="Authentication required")


@router.get("/me")
def me(request: Request) -> dict:
    enabled = get_settings().auth_enabled
    return {"enabled": enabled, "user": request.session.get("user") if enabled else None}


@router.get("/login")
async def login(request: Request):
    settings = get_settings()
    if not settings.auth_enabled:
        return RedirectResponse("/")
    return await oauth.sso.authorize_redirect(request, f"{settings.public_url.rstrip('/')}/api/auth/callback")


@router.get("/callback")
async def callback(request: Request):
    if not get_settings().auth_enabled:
        return RedirectResponse("/")
    try:
        token = await oauth.sso.authorize_access_token(request)
        profile = await oauth.sso.userinfo(token=token)
    except OAuthError as error:
        logger.warning("OIDC login failed: %s", error.error)
        raise HTTPException(status_code=401, detail="Login failed") from error
    request.session.clear()
    request.session["user"] = profile.get("preferred_username") or profile["sub"]
    return RedirectResponse("/")


@router.post("/logout")
def logout(request: Request) -> dict[str, str | None]:
    """End the local session and say where to go to end the provider's."""
    request.session.clear()
    return {"redirect": get_settings().oidc_logout_url or None}
