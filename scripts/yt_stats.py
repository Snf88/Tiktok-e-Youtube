"""Print the channel's videos with privacy status and public numbers (no secrets printed)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shorts.youtube import _service  # noqa: E402


def main() -> int:
    yt = _service()
    ch = yt.channels().list(part="statistics,contentDetails", mine=True).execute()["items"][0]
    print("channel", ch["statistics"])
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in
           yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50).execute()["items"]]
    if ids:
        for v in yt.videos().list(part="snippet,status,statistics,contentDetails", id=",".join(ids)).execute()["items"]:
            print(v["snippet"]["publishedAt"][:16], v["status"]["privacyStatus"], v["contentDetails"]["duration"],
                  "views", v["statistics"].get("viewCount"), "likes", v["statistics"].get("likeCount"),
                  "|", v["snippet"]["title"][:60])
    return 0


if __name__ == "__main__":
    sys.exit(main())
