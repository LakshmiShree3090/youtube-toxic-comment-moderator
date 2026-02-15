import os
import pickle
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.errors import HttpError

# -----------------------------
# CONFIG
# -----------------------------
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
THRESHOLD = 0.7

# -----------------------------
# LOAD ML
# -----------------------------
with open("toxic_vect.pkl", "rb") as f:
    vectorizer = pickle.load(f)

with open("toxic_model.pkl", "rb") as f:
    model = pickle.load(f)

# -----------------------------
# AUTH (STABLE VERSION)
# -----------------------------
def get_youtube():
    creds = None

    # Load existing token if available
    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            creds = pickle.load(token)

    # If no token or invalid → login once
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            "client_secret.json", SCOPES
        )
        creds = flow.run_local_server(port=0)

        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)

    return build("youtube", "v3", credentials=creds)


# -----------------------------
# CORE ENGINE (PRODUCTION SAFE)
# -----------------------------
def moderate_channel(preview_only=True):
    youtube = get_youtube()
    results = []

    # Confirm authenticated channel
    channel = youtube.channels().list(
        part="snippet,contentDetails",
        mine=True
    ).execute()
    channel_title = channel["items"][0]["snippet"]["title"]
    print("Authenticated channel:", channel_title)


    channel_title = channel["items"][0]["snippet"]["title"]
    print("Authenticated as channel:", channel_title)

    uploads_playlist = channel["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]

    next_video_page = None

    while True:
        playlist_items = youtube.playlistItems().list(
            part="snippet",
            playlistId=uploads_playlist,
            maxResults=50,
            pageToken=next_video_page
        ).execute()

        for video in playlist_items["items"]:
            video_id = video["snippet"]["resourceId"]["videoId"]

            next_comment_page = None

            while True:
                comments = youtube.commentThreads().list(
                    part="snippet",
                    videoId=video_id,
                    maxResults=100,
                    pageToken=next_comment_page,
                    textFormat="plainText"
                ).execute()



                for item in comments.get("items", []):
                    comment_data = item["snippet"]["topLevelComment"]
                    comment = comment_data["snippet"]["textDisplay"]
                    comment_id = comment_data["id"]

                    probability = model.predict_proba(
                        vectorizer.transform([comment])
                    )[0][1]

                    toxic = probability >= THRESHOLD
                    deleted = False

                    if toxic and not preview_only:
                        try:
                            youtube.comments().delete(id=comment_id).execute()
                            print("Deleted:", comment_id)
                            deleted = True
                        except HttpError as e:
                            print("Delete failed:", e)
                            deleted = False

                    results.append({
                        "video_id": video_id,
                        "comment": comment,
                        "probability": round(float(probability), 2),
                        "toxic": toxic,
                        "deleted": deleted
                    })

                next_comment_page = comments.get("nextPageToken")
                if not next_comment_page:
                    break

        next_video_page = playlist_items.get("nextPageToken")
        if not next_video_page:
            break

    return results
