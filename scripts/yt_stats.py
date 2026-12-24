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
    health(yt, ids[:6])
    retention(ids)
    return 0


def health(yt, ids: list[str]) -> None:
    """Anything on YouTube's side that could hold a video back: processing, rejection, region block, age limit."""
    if not ids:
        return
    print("health of the newest videos:")
    for v in yt.videos().list(part="status,contentDetails", id=",".join(ids)).execute()["items"]:
        st, cd = v["status"], v["contentDetails"]
        print("  ", v["id"], {k: st.get(k) for k in ("uploadStatus", "failureReason", "rejectionReason", "madeForKids",
                                                    "containsSyntheticMedia", "embeddable")},
              "region", cd.get("regionRestriction"), "rating", cd.get("contentRating"), "licensed", cd.get("licensedContent"))


def retention(ids: list[str]) -> None:
    """Average % viewed per video from the YouTube Analytics API. Needs the yt-analytics.readonly scope, which the
    refresh token only has after scripts/youtube_auth.py is run again (and the Analytics API is enabled in the
    Google Cloud project). Until then it prints why and changes nothing."""
    import os
    from datetime import date

    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    try:
        creds = Credentials(None, refresh_token="".join(os.environ["YOUTUBE_REFRESH_TOKEN"].split()),
                            token_uri="https://oauth2.googleapis.com/token",
                            client_id="".join(os.environ["YOUTUBE_CLIENT_ID"].split()),
                            client_secret="".join(os.environ["YOUTUBE_CLIENT_SECRET"].split()))  # no scopes: keep the granted ones
        ya = build("youtubeAnalytics", "v2", credentials=creds, cache_discovery=False)
        r = ya.reports().query(ids="channel==MINE", startDate="2026-12-01", endDate=date.today().isoformat(),
                               metrics="views,averageViewDuration,averageViewPercentage", dimensions="video",
                               filters="video==" + ",".join(ids[:50]), sort="-views").execute()
        print("retention (video, views, avg seconds watched, avg % viewed):")
        for row in r.get("rows", []):
            print("  ", *row)
        for dims in ("day", "day,insightTrafficSourceType"):
            r = ya.reports().query(ids="channel==MINE", startDate="2026-12-12", endDate=date.today().isoformat(),
                                   metrics="views,averageViewPercentage" if dims == "day" else "views",
                                   dimensions=dims, sort="day").execute()
            print(f"by {dims}:")
            for row in r.get("rows", []):
                print("  ", *row)
    except Exception as e:
        print(f"retention: not available yet ({str(e)[:160]})")


if __name__ == "__main__":
    sys.exit(main())
