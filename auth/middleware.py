from fastapi import Request
from fastapi.responses import JSONResponse
from firebase_admin import auth

PUBLIC_PATHS = (
    "/docs",
    "/openapi.json",
    "/auth/login",
    "/health",
    "/favicon.ico",
    "/internal/transcript",
    "/transcripts/structured",
)

async def auth_middleware(request: Request, call_next):
    
    # Allow CORS preflight
    if request.method == "OPTIONS":
        return await call_next(request)

    # Allow public paths
    for path in PUBLIC_PATHS:
        if request.url.path.startswith(path):
            return await call_next(request)
    auth_header = request.headers.get("Authorization")

    if not auth_header or not auth_header.startswith("Bearer "):
        return JSONResponse(
            status_code=401,
            content={"detail": "Missing token"},
        )
    token = auth_header.split(" ")[1]

    try:
        # ✅ Enforces:
        # - signature validity
        # - token expiry
        # - refresh-token revocation (logout)
        decoded = auth.verify_id_token(token, check_revoked=True)
    except auth.RevokedIdTokenError:
        return JSONResponse(
            status_code=401,
            content={"detail": "Token revoked"},
        )
    except Exception:
        return JSONResponse(
            status_code=401,
            content={"detail": "Invalid token"},
        )
    request.state.user = decoded
    return await call_next(request)
