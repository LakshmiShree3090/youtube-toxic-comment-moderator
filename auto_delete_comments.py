from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
import pickle
import os

# -----------------------------
# LOAD ML MODEL & VECTORIZER
# -----------------------------
with open("toxic_vect.pkl", "rb") as f:
    tox_vect = pickle.load(f)

with open("toxic_model.pkl", "rb") as f:
    tox_model = pickle.load(f)

# -----------------------------
# AUTHENTICATION (OAuth)
# -----------------------------
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]

def get_youtube():
    creds = None

    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            "client_secret.json", SCOPES
        )
        creds = flow.run_local_server(port=0)

        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)

    return build("youtube", "v3", credentials=creds)

youtube = get_youtube()

# -----------------------------
# SETTINGS
# -----------------------------
VIDEO_ID = "8N_TTWfFDrY"   # ✅ YOUR REAL VIDEO ID
THRESHOLD = 0.7

# -----------------------------
# FETCH & AUTO DELETE
# -----------------------------
try:
    request = youtube.commentThreads().list(
        part="snippet",
        videoId=VIDEO_ID,
        maxResults=20,
        textFormat="plainText"
    )

    response = request.execute()

    if "items" not in response or len(response["items"]) == 0:
        print("⚠️ No comments found.")
        exit()

    print("\n🚨 Auto moderation started\n")

    for item in response["items"]:
        comment_id = item["snippet"]["topLevelComment"]["id"]
        comment_text = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]

        prob = tox_model.predict_proba(
            tox_vect.transform([comment_text])
        )[0][1]

        if prob >= THRESHOLD:
            youtube.comments().delete(id=comment_id).execute()
            print(f"🗑️ Deleted TOXIC comment: {comment_text}")
        else:
            print(f"✅ Kept normal comment: {comment_text}")

except Exception as e:
    print("❌ Error:", e)
