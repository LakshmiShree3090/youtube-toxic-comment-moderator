import streamlit as st
import pandas as pd
from moderation_engine import moderate_channel

# -----------------------------
# STREAMLIT CONFIG
# -----------------------------
st.set_page_config(
    page_title="YouTube Toxic Comment Moderator",
    page_icon="🛡️",
    layout="wide"
)

# -----------------------------
# UI HEADER
# -----------------------------
st.title("🛡️ YouTube Toxic Comment Moderator")
st.write(
    "Automatically scan **all comments** on your YouTube channel and "
    "detect or delete toxic content using AI."
)

st.divider()

# -----------------------------
# MODE SELECTION
# -----------------------------
mode = st.radio(
    "Select Moderation Mode",
    ["Preview only (Safe)", "Auto-delete toxic comments"],
    horizontal=True
)

preview_only = mode == "Preview only (Safe)"

st.divider()

# -----------------------------
# RUN BUTTON
# -----------------------------
if st.button("▶️ Run Channel Moderation", use_container_width=True):

    with st.spinner("Scanning ALL comments on your YouTube channel..."):
        results = moderate_channel(preview_only=preview_only)

    if not results:
        st.warning("No comments found.")
        st.stop()

    df = pd.DataFrame(results)

    # -----------------------------
    # STATS
    # -----------------------------
    total = len(df)
    toxic_count = df["toxic"].sum()
    deleted_count = df["deleted"].sum()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Comments Scanned", total)
    col2.metric("Toxic Comments Found", toxic_count)
    col3.metric("Deleted Comments", deleted_count)

    st.divider()

    # -----------------------------
    # RESULTS TABLE
    # -----------------------------
    st.subheader("📊 Moderation Results")

    st.dataframe(
        df[["video_id", "comment", "probability", "toxic", "deleted"]],
        use_container_width=True
    )

    # -----------------------------
    # SUMMARY MESSAGE
    # -----------------------------
    if preview_only:
        st.info("Preview mode enabled. No comments were deleted.")
    else:
        st.success(
            f"Auto-delete completed. {deleted_count} toxic comments were removed."
        )
