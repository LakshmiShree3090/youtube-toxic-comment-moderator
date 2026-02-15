from googleapiclient.discovery import build
import pickle

# -----------------------------
# PASTE YOUR API KEY
# -----------------------------
API_KEY = "AIzaSyAUw8ufHHcsg5iyej-l8jfS-BYTlXqt4do"

# -----------------------------
# Load vectorizer & model
# -----------------------------
with open("toxic_vect.pkl", "rb") as f:
    vectorizer = pickle.load(f)

with open("toxic_model.pkl", "rb") as f:
    model = pickle.load(f)

# -----------------------------
# Fetch YouTube comments
# -----------------------------
def fetch_comments(video_id, max_comments=10):
    youtube = build("youtube", "v3", developerKey=API_KEY)

    request = youtube.commentThreads().list(
        part="snippet",
        videoId=video_id,
        maxResults=max_comments,
        textFormat="plainText"
    )

    response = request.execute()

    comments = []
    for item in response["items"]:
        comment = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
        comments.append(comment)

    return comments

# -----------------------------
# Analyze comments
# -----------------------------
def analyze_comments(video_id):
    comments = fetch_comments(video_id)

    print("\n🔍 YouTube Comment Moderation Results\n")

    for c in comments:
        vec = vectorizer.transform([c])
        score = model.predict_proba(vec)[0][1]

        label = "TOXIC ❌" if score >= 0.7 else "NORMAL ✅"

        print(f"Comment: {c}")
        print(f"Result : {label} (score={round(score,2)})")
        print("-" * 60)

# -----------------------------
# MAIN
# -----------------------------
if __name__ == "__main__":
    VIDEO_ID = "8N_TTWfFDrY"
   # you can change later
    analyze_comments(VIDEO_ID)
