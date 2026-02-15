from googleapiclient.discovery import build

# 🔑 PASTE YOUR API KEY HERE
API_KEY = "AIzaSyAUw8ufHHcsg5iyej-l8jfS-BYTlXqt4do"

# 🎥 YouTube video ID (example)
VIDEO_ID = "dQw4w9WgXcQ"  # you can change later

def fetch_comments():
    youtube = build(
        "youtube",
        "v3",
        developerKey=API_KEY
    )

    request = youtube.commentThreads().list(
        part="snippet",
        videoId=VIDEO_ID,
        maxResults=10,
        textFormat="plainText"
    )

    response = request.execute()

    print("\nTop 10 Comments:\n")
    for item in response["items"]:
        comment = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
        print("-", comment)


if __name__ == "__main__":
    fetch_comments()
