import os
import logging
from fastmcp import FastMCP
from fastmcp.server.proxy import ProxyClient
from fastmcp.server.auth.providers.google import GoogleProvider, GoogleTokenVerifier

logger = logging.getLogger(__name__)


class WhitelistedGoogleTokenVerifier(GoogleTokenVerifier):
    """GoogleTokenVerifier that rejects emails not in the whitelist."""

    def __init__(self, allowed_emails: list[str], **kwargs):
        super().__init__(**kwargs)
        self.allowed_emails = set(
            e.lower().strip() for e in allowed_emails if e.strip()
        )

    async def verify_token(self, token: str):
        access_token = await super().verify_token(token)
        if not access_token:
            return None

        email = access_token.claims.get("email", "").lower()
        if email not in self.allowed_emails:
            logger.warning("Access denied for %s (not in whitelist)", email)
            return None

        logger.info("Access granted for %s", email)
        return access_token


ALLOWED_EMAILS = os.environ.get("ALLOWED_EMAILS", "").split(",")
UPSTREAM_URL = os.environ["UPSTREAM_MCP_URL"]

auth = GoogleProvider(
    client_id=os.environ["GOOGLE_CLIENT_ID"],
    client_secret=os.environ["GOOGLE_CLIENT_SECRET"],
    base_url=os.environ["BASE_URL"],
)
# Workaround: GoogleProvider doesn't accept a custom token_verifier param yet
# See https://github.com/jlowin/fastmcp/issues/1907
auth._token_validator = WhitelistedGoogleTokenVerifier(
    allowed_emails=ALLOWED_EMAILS
)

proxy = FastMCP.as_proxy(
    ProxyClient(UPSTREAM_URL),
    name="Alomedika BO MCP",
    auth=auth,
)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    proxy.run(
        transport="http",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8000)),
    )
