import streamlit as st
from googleapiclient.discovery import build
import pickle

# -----------------------------
# LOAD ML MODEL + VECTORIZER
# -----------------------------
with open("toxic_vect.pkl", "rb") as f:
    vectorizer = pickle.load(f)

with open("toxic_model.pkl", "rb") as f:
    model = pickle.load(f)

# -----------------------------
# YOUTUBE API KEY
# -----------------------------
API_KEY = "AIzaSyAUw8ufHHcsg5iyej-l8jfS-BYTlXqt4do"

# -----------------------------
# FETCH COMMENTS FUNCTION
# -----------------------------
def fetch_comments(video_id, max_comments=20):
    youtube = build(
        "youtube", "v3",
        developerKey=API_KEY
    )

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
# STREAMLIT UI
# -----------------------------
st.title("YouTube Toxic Comment Moderator 🎥🛡️")
st.write("Paste a YouTube video URL to analyze comments")

video_url = st.text_input("YouTube Video URL")

if st.button("Analyze Comments"):
    if video_url.strip() == "":
        st.warning("Please enter a YouTube URL")
        st.stop()

    # Extract Video ID
    video_id = video_url.split("v=")[-1]

    comments = fetch_comments(video_id)

    st.subheader("Analysis Results")

    for comment in comments:
        vec = vectorizer.transform([comment])
        score = model.predict_proba(vec)[0][1]

        if score >= 0.7:
            st.error(f"❌ TOXIC ({round(score,2)})\n\n{comment}")
        else:
            st.success(f"✅ NORMAL ({round(score,2)})\n\n{comment}")
