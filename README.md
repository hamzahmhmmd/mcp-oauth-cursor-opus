# MCP OAuth Proxy

OAuth proxy for an n8n MCP server using [FastMCP](https://gofastmcp.com). Adds Google OAuth authentication with email whitelisting so only approved accounts can access the MCP server.

## Architecture

```
MCP Client (Cursor) → FastMCP OAuth Proxy (Render) → n8n MCP Server
```

The proxy handles the full MCP OAuth 2.1 spec (discovery, DCR, PKCE, token factory) and forwards authenticated requests to the upstream n8n MCP server.

## Setup

### 1. Google Cloud OAuth Credentials

1. Go to [Google Cloud Console > Credentials](https://console.cloud.google.com/apis/credentials)
2. Create an **OAuth 2.0 Client ID** (type: Web Application)
3. Add **Authorized Redirect URI**: `https://<your-render-url>/auth/callback`
4. Copy the **Client ID** and **Client Secret**

### 2. Deploy to Render

1. Push this repo to GitHub
2. Go to [Render Dashboard](https://dashboard.render.com) > **New** > **Web Service**
3. Connect your GitHub repo
4. Set the following environment variables:

| Variable | Value |
|---|---|
| `GOOGLE_CLIENT_ID` | From Google Cloud Console |
| `GOOGLE_CLIENT_SECRET` | From Google Cloud Console |
| `BASE_URL` | `https://<your-service-name>.onrender.com` |
| `UPSTREAM_MCP_URL` | `https://auto.hamzahmhmmd.me/mcp/alomedika-bo` |
| `ALLOWED_EMAILS` | Comma-separated emails, e.g. `alice@gmail.com,bob@company.com` |
| `PORT` | `8000` |

5. After deploy, update `BASE_URL` with the actual Render URL
6. Update Google OAuth **Authorized Redirect URI** with `<BASE_URL>/auth/callback`

### 3. Configure Cursor

Add the MCP server in Cursor settings (`.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "alomedika-bo": {
      "url": "https://<your-service-name>.onrender.com/mcp"
    }
  }
}
```

Cursor will automatically handle the OAuth flow (redirect to Google login, get token, etc).

## Managing Access

To add or remove users, update the `ALLOWED_EMAILS` environment variable on Render. Use a comma-separated list of email addresses:

```
user1@gmail.com,user2@company.com,user3@example.com
```

## Local Development

```bash
cp .env.example .env
# Edit .env with your credentials
pip install -r requirements.txt
python server.py
```
