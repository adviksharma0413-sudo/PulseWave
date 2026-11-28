import os
import urllib.parse
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="PulseWave", page_icon="🎵", layout="wide")

# Custom Dark PulseWave Styling
st.markdown("""
<style>
  .stApp { background: radial-gradient(circle at top right, #1e1b4b, #0b0f19 60%); }
  section[data-testid="stSidebar"] { background-color: #0f172a; border-right: 1px solid #1e293b; }
  h1, h2, h3 { color: #f8fafc !important; }
</style>
""", unsafe_allow_html=True)

# 1. Password Gate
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

# 2. Scan Subfolders inside static/
MEDIA_DIR = "static"
SUPPORTED_EXTS = (".mp3", ".wav", ".mp4")
os.makedirs(MEDIA_DIR, exist_ok=True)

library = {}
for root, _, files in os.walk(MEDIA_DIR):
    folder_name = os.path.relpath(root, MEDIA_DIR)
    if folder_name == ".":
        folder_name = "Uncategorized"
    valid_files = sorted(f for f in files if f.lower().endswith(SUPPORTED_EXTS))
    if valid_files:
        library[folder_name] = [os.path.join(root, f) for f in valid_files]

# 3. Sidebar Navigation
st.sidebar.title("🎵 PulseWave")

if not library:
    st.info("No .mp3, .wav, or .mp4 files found inside the 'static/' folder.")
    st.stop()

folders = ["All Folders"] + sorted(library.keys())
selected_folder = st.sidebar.selectbox("Playlist / Folder", folders)
search_query = st.sidebar.text_input("Search", placeholder="Type a track name...")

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

# Build static URL path
rel_path = os.path.relpath(selected_path, MEDIA_DIR).replace("\\", "/")
encoded_path = "/".join(urllib.parse.quote(part) for part in rel_path.split("/"))
media_url = f"/app/static/{encoded_path}"
folder_label = os.path.basename(os.path.dirname(selected_path))
track_title = os.path.splitext(selected_name)[0]
ext = os.path.splitext(selected_name)[1].lower()

# 4. Main PulseWave Stage (Visualizer for Audio, Custom Stage for Video)
if ext in (".mp3", ".wav"):
    player_html = f"""
    <div style="background: linear-gradient(145deg, #111827, #1e1b4b); border: 1px solid #312e81;
                border-radius: 20px; padding: 32px; color: #f8fafc; font-family: system-ui, sans-serif;
                text-align: center; box-shadow: 0 20px 40px rgba(0,0,0,0.4);">
      <div style="font-size: 12px; letter-spacing: 2px; text-transform: uppercase; color: #a78bfa; margin-bottom: 8px;">
        {folder_label}
      </div>
      <div style="font-size: 26px; font-weight: 700; margin-bottom: 24px;">
        {track_title}
      </div>

      <!-- Spinning Vinyl -->
      <div id="vinyl" style="width: 150px; height: 150px; margin: 0 auto 24px; border-radius: 50%;
                             background: radial-gradient(circle, #8b5cf6 0%, #8b5cf6 18%, #0f172a 19%, #1e293b 45%, #0f172a 47%, #020617 100%);
                             border: 4px solid #334155; box-shadow: 0 0 30px rgba(139,92,246,0.35);
                             display: flex; align-items: center; justify-content: center;">
        <div style="width: 18px; height: 18px; border-radius: 50%; background: #0b0f19;"></div>
      </div>

      <!-- Real-time Visualizer Canvas -->
      <canvas id="visualizer" width="700" height="140"
              style="width: 100%; max-width: 700px; height: 140px; border-radius: 12px;
                     background: rgba(2,6,23,0.6); margin-bottom: 20px;"></canvas>

      <audio id="audio" controls crossorigin="anonymous" style="width: 100%; max-width: 700px; outline: none;">
        <source src="{media_url}">
      </audio>
    </div>

    <style>
      @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      .spinning {{ animation: spin 6s linear infinite; }}
    </style>

    <script>
      const audio = document.getElementById('audio');
      const vinyl = document.getElementById('vinyl');
      const canvas = document.getElementById('visualizer');
      const ctx = canvas.getContext('2d');
      let audioCtx, analyser, source, dataArray;

      function initAudio() {{
        if (!audioCtx) {{
          audioCtx = new (window.AudioContext || window.webkitAudioContext)();
          analyser = audioCtx.createAnalyser();
          analyser.fftSize = 128;
          source = audioCtx.createMediaElementSource(audio);
          source.connect(analyser);
          analyser.connect(audioCtx.destination);
          dataArray = new Uint8Array(analyser.frequencyBinCount);
          draw();
        }}
        if (audioCtx.state === 'suspended') audioCtx.resume();
      }}

      function draw() {{
        requestAnimationFrame(draw);
        analyser.getByteFrequencyData(dataArray);
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        const barWidth = (canvas.width / dataArray.length) * 0.8;
        let x = 10;
        for (let i = 0; i < dataArray.length; i++) {{
          const barHeight = (dataArray[i] / 255) * (canvas.height - 16);
          const grad = ctx.createLinearGradient(0, canvas.height, 0, canvas.height - barHeight);
          grad.addColorStop(0, '#6366f1');
          grad.addColorStop(1, '#ec4899');
          ctx.fillStyle = grad;
          ctx.fillRect(x, canvas.height - barHeight, barWidth, barHeight);
          x += barWidth + 3;
        }}
      }}

      audio.addEventListener('play', () => {{ initAudio(); vinyl.classList.add('spinning'); }});
      audio.addEventListener('pause', () => vinyl.classList.remove('spinning'));
      audio.addEventListener('ended', () => vinyl.classList.remove('spinning'));
    </script>
    """
    components.html(player_html, height=520)

elif ext == ".mp4":
    st.caption(f"Folder: {folder_label}")
    st.header(track_title)
    st.video(selected_path)