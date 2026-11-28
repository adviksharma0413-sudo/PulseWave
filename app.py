import os
import streamlit as st

st.set_page_config(page_title="PulseWave", page_icon="🎵", layout="wide")

# 1. Password Gate (set APP_PASSWORD in Streamlit Cloud Secrets)
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔒 PulseWave Login")
    pwd = st.text_input("Enter Access Password", type="password")
    if st.button("Unlock"):
        if pwd == st.secrets.get("APP_PASSWORD", "1234"):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Incorrect password.")
    st.stop()

# 2. Scan Subfolders & Supported Media
MEDIA_DIR = "media"
SUPPORTED_EXTS = (".mp3", ".wav", ".mp4")
os.makedirs(MEDIA_DIR, exist_ok=True)

library = {}
for root, _, files in os.walk(MEDIA_DIR):
    folder_name = os.path.relpath(root, MEDIA_DIR)
    if folder_name == ".":
        folder_name = "Uncategorized"
    valid_files = sorted(
        f for f in files if f.lower().endswith(SUPPORTED_EXTS)
    )
    if valid_files:
        library[folder_name] = [os.path.join(root, f) for f in valid_files]

# 3. Sidebar Navigation
st.sidebar.title("🎵 PulseWave")

if not library:
    st.info("No .mp3, .wav, or .mp4 files found inside the 'media/' folder.")
    st.stop()

folders = ["All Folders"] + sorted(library.keys())
selected_folder = st.sidebar.selectbox("Playlist / Folder", folders)
search_query = st.sidebar.text_input("Search", placeholder="Type a track name...")

# Build filtered track list
if selected_folder == "All Folders":
    tracks = [path for paths in library.values() for path in paths]
else:
    tracks = library[selected_folder]

filtered_tracks = [
    t for t in tracks if search_query.lower() in os.path.basename(t).lower()
]

if not filtered_tracks:
    st.warning("No tracks match your search.")
    st.stop()

track_map = {os.path.basename(t): t for t in filtered_tracks}
selected_name = st.sidebar.radio("Tracks", list(track_map.keys()))
selected_path = track_map[selected_name]

# 4. Main Player Stage
st.caption(f"Folder: {os.path.basename(os.path.dirname(selected_path))}")
st.header(os.path.splitext(selected_name)[0])

ext = os.path.splitext(selected_name)[1].lower()
if ext == ".mp3":
    st.audio(selected_path, format="audio/mp3")
elif ext == ".wav":
    st.audio(selected_path, format="audio/wav")
elif ext == ".mp4":
    st.video(selected_path)