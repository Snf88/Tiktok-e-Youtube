"""Run ONCE on your own computer to get the YouTube refresh token.

    pip install google-auth-oauthlib
    python scripts/youtube_auth.py path/to/client_secret.json

A browser opens; log in with the Google account that owns the channel and accept.
The script prints three values: put them in GitHub > Settings > Secrets and variables > Actions.
Never commit client_secret.json or the printed values.
"""
import json
import sys

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/yt-analytics.readonly"]  # 16 Dec 2026: % viewed per video

if len(sys.argv) != 2:
    sys.exit(__doc__)
flow = InstalledAppFlow.from_client_secrets_file(sys.argv[1], SCOPES)
# A "Web application" client needs this exact redirect URI registered: http://localhost:8080/
creds = flow.run_local_server(port=8080, access_type="offline", prompt="consent")
info = json.load(open(sys.argv[1]))
info = info.get("installed") or info.get("web")
print("\nCopy these into GitHub secrets:\n")
print(f"YOUTUBE_CLIENT_ID      = {info['client_id']}")
print(f"YOUTUBE_CLIENT_SECRET  = {info['client_secret']}")
print(f"YOUTUBE_REFRESH_TOKEN  = {creds.refresh_token}")
