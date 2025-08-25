import time
import requests
import streamlit as st

st.set_page_config(page_title="HeyGen Demo", page_icon="🎬", layout="centered")

API_KEY = st.secrets.get("HEYGEN_API_KEY", "")
HEADERS = {"X-Api-Key": API_KEY, "Content-Type": "application/json"}

GEN_URL = "https://api.heygen.com/v2/video/generate"
STATUS_URL = "https://api.heygen.com/v1/video_status.get"

st.title("🎬 HeyGen Talking Photo — Quick Demo")

with st.sidebar:
    st.markdown("### Settings")
    interval = st.number_input("Poll interval (seconds)", min_value=3, max_value=30, value=5, step=1)
    timeout = st.number_input("Timeout (seconds)", min_value=30, max_value=600, value=180, step=10)
    st.markdown("---")
    st.caption("Tip: Use smaller dimensions for faster renders.")

with st.expander("Generation Options", expanded=True):
    input_text = st.text_area(
        "Script",
        value="Remember: A friend in need is a friend indeed.",
        height=120,
        help="What the avatar will say."
    )
    col1, col2 = st.columns(2)
    with col1:
        talking_photo_id = st.text_input(
            "Talking Photo ID",
            value="563dbcb926ca467188159264c1563170",
            help="Use a preset or one you created in HeyGen."
        )
    with col2:
        voice_id = st.text_input(
            "Voice ID",
            value="453c20e1525a429080e2ad9e4b26f2cd",
            help="Pick a HeyGen voice ID."
        )
    w, h = st.columns(2)
    with w:
        width = st.number_input("Width", value=720, min_value=256, max_value=1920, step=16)
    with h:
        height = st.number_input("Height", value=720, min_value=256, max_value=1920, step=16)

disabled = not (API_KEY and input_text.strip() and talking_photo_id.strip() and voice_id.strip())
go = st.button("➡️ Generate Video", type="primary", disabled=disabled)

if disabled and st.session_state.get("warned") is not True:
    st.session_state["warned"] = True
    if not API_KEY:
        st.warning("Add your HEYGEN_API_KEY in `.streamlit/secrets.toml` to enable generation.")

def request_generate(text: str, tpid: str, vid: str, w: int, h: int) -> str:
    body = {
        "video_inputs": [{
            "character": {"type": "talking_photo", "talking_photo_id": tpid},
            "voice": {"type": "text", "input_text": text, "voice_id": vid}
        }],
        "dimension": {"width": int(w), "height": int(h)}
    }
    r = requests.post(GEN_URL, headers=HEADERS, json=body, timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"Generate error: {r.text}")
    data = r.json()
    job_id = data.get("data", {}).get("video_id")
    if not job_id:
        raise RuntimeError(f"Unexpected response: {data}")
    return job_id

def poll_status(video_id: str, max_wait_sec: int = 180, interval: int = 5) -> str:
    start = time.time()
    progress = st.progress(0, text="Submitting…")
    note = st.empty()
    while True:
        r = requests.get(f"{STATUS_URL}?video_id={video_id}", headers=HEADERS, timeout=60)
        js = r.json()
        status = js.get("data", {}).get("status")
        video_url = js.get("data", {}).get("video_url")
        error = js.get("data", {}).get("error")
        elapsed = time.time() - start
        pct = min(0.95, elapsed / max_wait_sec)
        progress.progress(pct, text=f"Status: {status or 'unknown'} · {int(elapsed)}s")

        if status == "completed" and video_url:
            progress.progress(1.0, text="Completed!")
            return video_url
        if status == "failed":
            raise RuntimeError(f"Generation failed: {error or 'Unknown error'}")
        if elapsed > max_wait_sec:
            raise TimeoutError("Timed out waiting for completion.")
        note.info("Processing… checking again in a few seconds.")
        time.sleep(interval)

if go:
    try:
        with st.spinner("Starting generation…"):
            video_id = request_generate(input_text, talking_photo_id, voice_id, width, height)
        st.success(f"Video started: `{video_id}`")
        url = poll_status(video_id, max_wait_sec=int(timeout), interval=int(interval))
        st.video(url)
        # Allow download
        try:
            content = requests.get(url, timeout=120).content
            st.download_button("Download MP4", data=content, file_name="generated_video.mp4")
        except Exception as dl_err:
            st.info("Video is hosted remotely. If the download button fails, open the video above and use your browser's save option.")
        st.toast("Video ready!", icon="✅")
    except Exception as e:
        st.error(str(e))
        st.stop()
