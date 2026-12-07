import os
import time
import uuid
import requests
import streamlit as st

# Force immediate output flushing for Streamlit Cloud logs
import builtins
def print(*args, **kwargs):
    kwargs.setdefault('flush', True)
    builtins.print(*args, **kwargs)

# Configure page settings
st.set_page_config(
    page_title="Multilingual Video Subtitle Generator",
    page_icon="video",
    layout="centered"
)

# Inject custom CSS for dark editorial design
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&display=swap');

    /* Global page background & typography */
    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background-color: #121211 !important;
        color: #EDEAE3 !important;
        font-family: 'Instrument Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    .stApp, .stApp p, .stApp span:not([data-testid="stIconMaterial"]), .stApp label, .stApp div, .stApp button, .stApp input, .stApp textarea,
    div[role="dialog"], div[role="dialog"] p, div[role="dialog"] span:not([data-testid="stIconMaterial"]), div[role="dialog"] label, div[role="dialog"] button, div[role="dialog"] input, div[role="dialog"] textarea {
        font-family: 'Instrument Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Hide Streamlit chrome */
    #MainMenu, footer, header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {
        visibility: hidden !important;
        display: none !important;
    }

    /* Centered 1120px max-width container */
    .block-container, [data-testid="stMainBlockContainer"] {
        max-width: 1120px !important;
        width: 100% !important;
        margin: 0 auto !important;
        padding: 64px 24px 36px 24px !important;
    }

    /* Upload two-column layout: 64px gap, vertically centered, stacks on small screens */
    [data-testid="stHorizontalBlock"]:has(.hero-title) {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        align-items: center !important;
        gap: 64px !important;
        margin-bottom: 48px !important;
    }

    [data-testid="stHorizontalBlock"]:has(.hero-title) > [data-testid="stColumn"] {
        flex: 1 1 0% !important;
        width: auto !important;
        min-width: 0 !important;
    }

    [data-testid="stHorizontalBlock"]:has(.hero-title) > [data-testid="stColumn"]:last-child {
        flex: 1.05 1 0% !important;
    }

    @media (max-width: 820px) {
        [data-testid="stHorizontalBlock"]:has(.hero-title) {
            flex-direction: column !important;
            flex-wrap: wrap !important;
            align-items: stretch !important;
            gap: 32px !important;
            margin-bottom: 32px !important;
        }
        [data-testid="stHorizontalBlock"]:has(.hero-title) > [data-testid="stColumn"],
        [data-testid="stHorizontalBlock"]:has(.hero-title) > [data-testid="stColumn"]:last-child {
            width: 100% !important;
            flex: 1 1 100% !important;
        }
        .block-container, [data-testid="stMainBlockContainer"] {
            padding: 36px 18px 28px 18px !important;
        }
    }

    /* Hero Title & Description */
    .hero-title {
        color: #EDEAE3;
        font-weight: 600;
        font-size: 46px;
        line-height: 1.08;
        letter-spacing: -0.025em;
        text-align: left;
        margin: 0 0 20px 0;
    }

    .hero-subtitle {
        color: #A9A69E;
        font-size: 17px;
        font-weight: 400;
        line-height: 1.55;
        text-align: left;
        margin: 0;
        max-width: 440px;
    }

    @media (max-width: 820px) {
        .hero-title {
            font-size: 34px;
        }
        .hero-subtitle {
            font-size: 16px;
            max-width: 100%;
        }
    }

    /* Uploader widget label & help icon */
    [data-testid="stFileUploader"] > label,
    [data-testid="stFileUploader"] [data-testid="stWidgetLabel"] {
        color: #EDEAE3 !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        margin-bottom: 10px !important;
    }

    [data-testid="stFileUploader"] [data-testid="stWidgetLabel"] p {
        color: #EDEAE3 !important;
        font-size: 14px !important;
        font-weight: 500 !important;
    }

    [data-testid="stFileUploader"] [data-testid="stTooltipHoverTarget"] svg {
        color: #A9A69E !important;
        stroke: #A9A69E !important;
    }

    [data-testid="stFileUploader"] [data-testid="stTooltipHoverTarget"]:hover svg {
        color: #F5C542 !important;
        stroke: #F5C542 !important;
    }

    /* File Uploader: ONE solid 16:10 box (min-height 260px), no second nested box */
    [data-testid="stFileUploader"] {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        box-shadow: none !important;
    }

    [data-testid="stFileUploaderDropzone"] {
        background-color: #191917 !important;
        border: 1px solid #2E2D29 !important;
        border-radius: 12px !important;
        aspect-ratio: 16 / 10;
        min-height: 260px !important;
        width: 100% !important;
        padding: 28px 24px !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 14px !important;
        text-align: center !important;
        box-shadow: none !important;
        transition: border-color 0.15s ease !important;
    }

    [data-testid="stFileUploaderDropzone"]:hover,
    [data-testid="stFileUploaderDropzone"]:focus-within,
    [data-testid="stFileUploaderDropzone"][aria-drag="true"] {
        border-color: #F5C542 !important;
        background-color: #191917 !important;
    }

    /* Subtle outline subtitle icon above button */
    [data-testid="stFileUploaderDropzone"]::before {
        content: "";
        display: block;
        width: 30px;
        height: 22px;
        order: 1;
        background-repeat: no-repeat;
        background-position: center;
        background-size: contain;
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='30' height='22' viewBox='0 0 30 22' fill='none'%3E%3Crect x='1' y='1' width='28' height='20' rx='3' stroke='%23A9A69E' stroke-width='1.5'/%3E%3Cline x1='7' y1='13.5' x2='17' y2='13.5' stroke='%23A9A69E' stroke-width='1.5' stroke-linecap='round'/%3E%3Cline x1='20' y1='13.5' x2='23' y2='13.5' stroke='%23A9A69E' stroke-width='1.5' stroke-linecap='round'/%3E%3Cline x1='7' y1='16.8' x2='12' y2='16.8' stroke='%23A9A69E' stroke-width='1.5' stroke-linecap='round'/%3E%3Cline x1='15' y1='16.8' x2='23' y2='16.8' stroke='%23A9A69E' stroke-width='1.5' stroke-linecap='round'/%3E%3C/svg%3E");
    }

    /* Place file limit instructions below button */
    [data-testid="stFileUploaderDropzoneInstructions"],
    [data-testid="stFileUploaderDropzoneInstructions"] > div {
        order: 3 !important;
        flex: 0 0 auto !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        margin: 0 !important;
        padding: 0 !important;
        min-height: 0 !important;
        height: auto !important;
        background: transparent !important;
        border: none !important;
    }

    [data-testid="stFileUploaderDropzoneInstructions"] span,
    [data-testid="stFileUploaderDropzoneInstructions"] small {
        color: #A9A69E !important;
        font-size: 13px !important;
        font-weight: 400 !important;
        line-height: 1.4 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Button wrapper flex order = 2 (between icon and limit text) */
    [data-testid="stFileUploaderDropzone"] > span {
        order: 2 !important;
        flex: 0 0 auto !important;
        display: flex !important;
        justify-content: center !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Yellow Upload button inside dropzone (48px tall) */
    [data-testid="stFileUploaderDropzone"] button {
        order: 2 !important;
        background-color: #F5C542 !important;
        color: #161408 !important;
        border: 1px solid #F5C542 !important;
        border-radius: 6px !important;
        height: 48px !important;
        min-height: 48px !important;
        padding: 0 30px !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        width: auto !important;
        margin: 0 !important;
        gap: 0 !important;
        box-shadow: none !important;
        cursor: pointer !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
    }

    [data-testid="stFileUploaderDropzone"] button div,
    [data-testid="stFileUploaderDropzone"] button span {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    [data-testid="stFileUploaderDropzone"] button span:has([data-testid="stIconMaterial"]):not(:has(p)),
    [data-testid="stFileUploaderDropzone"] button span:has(svg):not(:has(p)),
    [data-testid="stFileUploaderDropzone"] button [data-testid="stIconMaterial"] {
        display: none !important;
        width: 0 !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    [data-testid="stFileUploaderDropzone"] button p,
    [data-testid="stFileUploaderDropzone"] button span {
        color: #161408 !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        line-height: 1 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    [data-testid="stFileUploaderDropzone"] button:hover {
        background-color: #E7B836 !important;
        border-color: #E7B836 !important;
    }

    /* Uploaded file list shown below dropzone */
    [data-testid="stFileUploaderFile"] {
        background-color: #191917 !important;
        border: 1px solid #2E2D29 !important;
        border-radius: 12px !important;
        padding: 10px 14px !important;
        margin-top: 12px !important;
        color: #EDEAE3 !important;
    }

    [data-testid="stFileUploaderFileName"] {
        color: #EDEAE3 !important;
        font-size: 14px !important;
        font-weight: 500 !important;
    }

    [data-testid="stFileUploaderFile"] small {
        color: #A9A69E !important;
    }

    [data-testid="stFileUploaderDeleteBtn"] button {
        background: transparent !important;
        border: none !important;
        color: #A9A69E !important;
        width: auto !important;
        padding: 4px !important;
        margin: 0 !important;
    }

    [data-testid="stFileUploaderDeleteBtn"] button:hover {
        color: #F5C542 !important;
    }

    /* Dialog Panels */
    div[role="dialog"] {
        background-color: #191917 !important;
        border: 1px solid #2E2D29 !important;
        border-radius: 12px !important;
        box-shadow: none !important;
        padding: 28px !important;
        color: #EDEAE3 !important;
    }

    div[role="dialog"] h1, div[role="dialog"] h2, div[role="dialog"] h3,
    [data-testid="stDialogHeader"] {
        color: #EDEAE3 !important;
        font-weight: 600 !important;
    }

    .custom-card-header {
        font-weight: 600;
        color: #EDEAE3;
        font-size: 1.2rem;
        margin-top: 0.25rem;
        margin-bottom: 1rem;
        letter-spacing: -0.01em;
    }

    /* Buttons (Primary = #F5C542 / #161408, Secondary = #121211 / #2E2D29) */
    div.stButton > button,
    .stDownloadButton > button {
        border-radius: 6px !important;
        padding: 10px 18px !important;
        min-height: 44px !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        box-shadow: none !important;
        width: 100% !important;
        margin-top: 10px;
        transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease !important;
    }

    div.stButton > button[kind="primary"],
    div.stButton > button[data-testid="stBaseButton-primary"],
    .stDownloadButton > button[kind="primary"],
    .stDownloadButton > button[data-testid="stBaseButton-primary"] {
        background-color: #F5C542 !important;
        color: #161408 !important;
        border: 1px solid #F5C542 !important;
    }

    div.stButton > button[kind="primary"] p,
    div.stButton > button[data-testid="stBaseButton-primary"] p,
    .stDownloadButton > button[kind="primary"] p,
    .stDownloadButton > button[data-testid="stBaseButton-primary"] p {
        color: #161408 !important;
    }

    div.stButton > button[kind="primary"]:hover,
    div.stButton > button[data-testid="stBaseButton-primary"]:hover,
    .stDownloadButton > button[kind="primary"]:hover,
    .stDownloadButton > button[data-testid="stBaseButton-primary"]:hover {
        background-color: #E7B836 !important;
        border-color: #E7B836 !important;
    }

    div.stButton > button[kind="secondary"],
    div.stButton > button[data-testid="stBaseButton-secondary"],
    .stDownloadButton > button[kind="secondary"],
    .stDownloadButton > button[data-testid="stBaseButton-secondary"] {
        background-color: #121211 !important;
        color: #EDEAE3 !important;
        border: 1px solid #2E2D29 !important;
    }

    div.stButton > button[kind="secondary"]:hover,
    div.stButton > button[data-testid="stBaseButton-secondary"]:hover,
    .stDownloadButton > button[kind="secondary"]:hover,
    .stDownloadButton > button[data-testid="stBaseButton-secondary"]:hover {
        border-color: #F5C542 !important;
        color: #F5C542 !important;
    }

    div.stButton > button:disabled,
    .stDownloadButton > button:disabled {
        opacity: 0.45 !important;
        cursor: not-allowed !important;
    }

    /* Form Controls: Dropdowns, Inputs, Textareas, Checkboxes, Expanders */
    [data-testid="stSelectbox"] label p,
    [data-testid="stTextInput"] label p,
    [data-testid="stTextArea"] label p,
    [data-testid="stCheckbox"] label p,
    [data-testid="stSlider"] label p,
    [data-testid="stColorPicker"] label p {
        color: #EDEAE3 !important;
        font-size: 14px !important;
        font-weight: 500 !important;
    }

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"],
    div[data-baseweb="textarea"],
    [data-testid="stTextArea"] textarea {
        background-color: #121211 !important;
        border: 1px solid #2E2D29 !important;
        border-radius: 6px !important;
        color: #EDEAE3 !important;
        box-shadow: none !important;
    }

    div[data-baseweb="select"] > div:focus-within,
    div[data-baseweb="input"]:focus-within,
    [data-testid="stTextArea"] textarea:focus {
        border-color: #F5C542 !important;
    }

    div[data-baseweb="input"] input,
    div[data-baseweb="select"] span,
    [data-testid="stTextArea"] textarea {
        color: #EDEAE3 !important;
    }

    [role="listbox"] {
        background-color: #191917 !important;
        border: 1px solid #2E2D29 !important;
        border-radius: 6px !important;
    }

    [role="option"] {
        color: #EDEAE3 !important;
    }

    [role="option"]:hover,
    [role="option"][aria-selected="true"] {
        background-color: #24231F !important;
        color: #F5C542 !important;
    }

    /* Checkboxes, Sliders & Progress */
    [data-testid="stCheckbox"] input:checked + div,
    [data-baseweb="checkbox"] [aria-checked="true"] {
        background-color: #F5C542 !important;
        border-color: #F5C542 !important;
    }

    [data-testid="stProgress"] > div > div > div {
        background-color: #F5C542 !important;
    }

    /* Expander */
    [data-testid="stExpander"] {
        background-color: #121211 !important;
        border: 1px solid #2E2D29 !important;
        border-radius: 12px !important;
    }

    [data-testid="stExpander"] summary {
        color: #EDEAE3 !important;
    }

    /* Alerts & Messages */
    div.stAlert, [data-testid="stAlert"], [data-testid="stNotification"] {
        background-color: #191917 !important;
        border: 1px solid #2E2D29 !important;
        border-radius: 12px !important;
        color: #EDEAE3 !important;
        box-shadow: none !important;
    }

    /* Video & Image Previews */
    [data-testid="stVideo"] video,
    [data-testid="stImage"] img {
        border: 1px solid #2E2D29 !important;
        border-radius: 12px !important;
    }

    /* Dividers & Captions */
    hr {
        border-color: #2E2D29 !important;
        margin: 1.5rem 0 !important;
    }

    .stCaption, [data-testid="stCaptionContainer"] {
        color: #A9A69E !important;
    }

    /* Progress Loader Container */
    .loader-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 32px 24px;
        background: #121211 !important;
        border: 1px solid #2E2D29 !important;
        border-radius: 12px !important;
        box-shadow: none !important;
        margin: 20px auto !important;
        max-width: 420px !important;
        text-align: center;
    }

    .clean-spinner {
        width: 36px;
        height: 36px;
        border: 3px solid #2E2D29;
        border-top-color: #F5C542;
        border-radius: 50%;
        animation: spinner-rotate 0.8s linear infinite;
        margin-bottom: 16px;
    }

    @keyframes spinner-rotate {
        to {
            transform: rotate(360deg);
        }
    }

    .loader-title {
        color: #EDEAE3 !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
        margin-bottom: 6px !important;
    }

    .loader-subtitle {
        color: #A9A69E !important;
        font-size: 0.9rem !important;
        font-weight: 400 !important;
    }

    /* Font Preview Banner */
    .font-preview-banner {
        background-color: #121211;
        padding: 12px 16px;
        border-radius: 12px;
        border: 1px solid #2E2D29;
        text-align: center;
        margin: 12px 0 20px 0;
        width: 100%;
    }

    .font-preview-sample {
        font-size: 1.2rem;
        color: #EDEAE3;
        font-weight: 600;
    }

    /* Footer */
    .app-footer {
        border-top: 1px solid #2E2D29;
        margin-top: 56px;
        padding-top: 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
        font-size: 13px;
        color: #A9A69E;
    }

    .app-footer-links {
        display: flex;
        align-items: center;
        gap: 24px;
    }

    .app-footer-links a {
        color: #EDEAE3;
        text-decoration: underline;
        text-underline-offset: 4px;
        transition: color 0.15s ease;
    }

    .app-footer-links a:hover {
        color: #F5C542;
    }

    /* Hide empty style element containers */
    div.element-container:has(style) {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Font dropdown options rendered in their native font family */
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(1),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(1) { font-family: 'Arial', sans-serif !important; }
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(2),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(2) { font-family: 'Arial Black', sans-serif !important; }
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(3),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(3) { font-family: 'Calibri', sans-serif !important; }
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(4),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(4) { font-family: 'Comic Sans MS', cursive !important; }
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(5),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(5) { font-family: 'Consolas', monospace !important; }
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(6),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(6) { font-family: 'Courier New', monospace !important; }
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(7),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(7) { font-family: 'Georgia', serif !important; }
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(8),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(8) { font-family: 'Impact', sans-serif !important; }
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(9),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(9) { font-family: 'Tahoma', sans-serif !important; }
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(10),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(10) { font-family: 'Times New Roman', serif !important; }
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(11),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(11) { font-family: 'Trebuchet MS', sans-serif !important; }
    [role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) [role="option"]:nth-child(12),
    ul[role="listbox"]:has(> :nth-child(12)):not(:has(> :nth-child(13))) li:nth-child(12) { font-family: 'Verdana', sans-serif !important; }
    </style>
    """,
    unsafe_allow_html=True
)

# API Configuration
API_URL = os.environ.get("API_URL", "http://localhost:8000")

# Check if backend FastAPI server is running
if "use_api" not in st.session_state:
    try:
        health_resp = requests.get(f"{API_URL}/health", timeout=1.5)
        st.session_state.use_api = health_resp.status_code == 200 and health_resp.json().get("status") == "ok"
    except Exception:
        st.session_state.use_api = False

# Try importing core engine locally for Standalone Mode fallback
try:
    from core_engine import process_video, generate_subtitle_preview, transcribe_video, translate_srt, parse_srt, write_srt
    from security import sanitize_filename
    LOCAL_ENGINE_AVAILABLE = True
except ImportError:
    LOCAL_ENGINE_AVAILABLE = False
    def sanitize_filename(name: str) -> str:
        return os.path.basename(name or "video.mp4").replace("'", "_")


def compile_srt_content(blocks) -> str:
    """
    Serialize subtitle timeline blocks into standard SRT format.
    """
    if not blocks:
        return ""
    parts = []
    for block in blocks:
        parts.append(f"{block['index']}\n{block['timestamp']}\n{block['text']}\n")
    return "\n".join(parts) + "\n"


def _get_secret(key: str, default=None):
    """
    Safely read from Streamlit secrets without raising StreamlitSecretNotFoundError locally.
    """
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return os.environ.get(key, default)


def render_orbit_loader(title: str, subtitle: str):
    """
    Renders a custom CSS animated clean circular spinner with title and subtitle labels.
    """
    st.markdown(
        f"""
        <div class="loader-container">
            <div class="clean-spinner"></div>
            <div class="loader-title">{title}</div>
            <div class="loader-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# Standalone SMTP notifier helper
def send_standalone_email(to_email: str, status: str, original_filename: str, error_reason: str = None):
    host = _get_secret("SMTP_HOST")
    port = _get_secret("SMTP_PORT")
    username = _get_secret("SMTP_USERNAME")
    password = _get_secret("SMTP_PASSWORD")
    from_email = _get_secret("SMTP_FROM_EMAIL", username)
    
    if not all([host, port, username, password]):
        print("Standalone Email Notification skipped: SMTP credentials are not configured.")
        return
        
    try:
        import html
        import smtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText
        
        safe_filename = html.escape(str(original_filename or "video"))
        safe_error = html.escape(str(error_reason or "Unknown error"))

        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"Subtitle Task: {safe_filename} - {status.upper()}"
        msg["From"] = from_email
        msg["To"] = to_email
        
        if status == "completed":
            html = f"""
            <html>
            <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 30px; color: #374151; background-color: #F3F4F6; margin: 0;">
                <div style="max-width: 600px; margin: 0 auto; background: #FFFFFF; padding: 40px; border-radius: 16px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); border: 1px solid #E5E7EB;">
                    <h2 style="color: #1F2937; border-bottom: 2px solid #F3F4F6; padding-bottom: 15px; margin-top: 0; font-size: 1.4rem; font-weight: 700;">
                        Subtitle Generation Complete!
                    </h2>
                    <p style="font-size: 15px; line-height: 1.6; margin-top: 20px; color: #4B5563;">
                        Your video <strong>{safe_filename}</strong> has been successfully subtitled.
                    </p>
                    <div style="background-color: #EFF6FF; border-left: 4px solid #3B82F6; padding: 18px 20px; border-radius: 0 12px 12px 0; margin: 25px 0;">
                        <p style="font-size: 14.5px; line-height: 1.6; color: #1E3A8A; margin: 0;">
                            For maximum security and high-speed delivery, your subtitled video is compiled and served directly within your active browser tab.
                        </p>
                        <p style="font-size: 14.5px; line-height: 1.6; color: #1E3A8A; margin-top: 10px; margin-bottom: 0; font-weight: 600;">
                            Please return to the website tab in your browser to download your video immediately at full speed.
                        </p>
                    </div>
                    <p style="font-size: 15px; line-height: 1.6; color: #4B5563;">
                        Thank you for using our service!
                    </p>
                    <hr style="border: 0; border-top: 1px solid #F3F4F6; margin-top: 35px;" />
                    <p style="font-size: 12px; color: #9CA3AF; text-align: center; margin-bottom: 0;">
                        This is an automated notification from the Multilingual Video Subtitle Generator.
                    </p>
                </div>
            </body>
            </html>
            """
        else:
            html = f"""
            <html>
            <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 30px; color: #374151; background-color: #F3F4F6; margin: 0;">
                <div style="max-width: 600px; margin: 0 auto; background: #FFFFFF; padding: 40px; border-radius: 16px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); border: 1px solid #E5E7EB;">
                    <h2 style="color: #EF4444; border-bottom: 2px solid #E5E7EB; padding-bottom: 12px; margin-top: 0;">Subtitle Generation Failed</h2>
                    <p style="font-size: 15px; line-height: 1.6; color: #374151;">Unfortunately, processing your video <strong>{safe_filename}</strong> ran into an error.</p>
                    <p style="font-size: 15px; line-height: 1.6;"><strong>Error Reason:</strong></p>
                    <blockquote style="background: #F9FAFB; border-left: 4px solid #EF4444; margin: 1.5em 0; padding: 12px 16px; border-radius: 0 8px 8px 0;">
                        <code style="font-family: monospace; color: #EF4444;">{safe_error}</code>
                    </blockquote>
                    <hr style="border: 0; border-top: 1px solid #E5E7EB; margin-top: 30px;" />
                    <p style="font-size: 12px; color: #9CA3AF; text-align: center;">This is an automated notification from the Multilingual Video Subtitle Generator.</p>
                </div>
            </body>
            </html>
            """
        msg.attach(MIMEText(html, "html"))
        
        server = smtplib.SMTP(host, int(port))
        server.starttls()
        server.login(username, password)
        server.sendmail(from_email, to_email, msg.as_string())
        server.close()
        print(f"Standalone email notification sent to {to_email}")
    except Exception as e:
        print(f"Failed to send email notification in standalone: {e}")


# Language mapping
LANGUAGES = {
    # English & Regional Dialects
    "English (Global)": "en",
    "English (Australian)": "en",
    "English (British)": "en",
    "English (American)": "en",
    
    # Western & Central European
    "Spanish (Español)": "es",
    "French (Français)": "fr",
    "German (Deutsch)": "de",
    "Italian (Italiano)": "it",
    "Portuguese (Português)": "pt",
    "Dutch (Nederlands)": "nl",
    "Afrikaans": "af",
    "Basque (Euskara)": "eu",
    "Catalan (Català)": "ca",
    "Galician (Galego)": "gl",
    "Icelandic (Íslenska)": "is",
    "Latin (Latina)": "la",
    "Luxembourgish (Lëtzebuergesch)": "lb",
    "Welsh (Cymraeg)": "cy",
    
    # Eastern European & Slavic
    "Albanian (Shqip)": "sq",
    "Belarusian (Беларуская)": "be",
    "Bosnian (Bosanski)": "bs",
    "Bulgarian (Български)": "bg",
    "Croatian (Hrvatski)": "hr",
    "Czech (Čeština)": "cs",
    "Estonian (Eesti)": "et",
    "Hungarian (Magyar)": "hu",
    "Latvian (Latviešu)": "lv",
    "Lithuanian (Lietuvių)": "lt",
    "Macedonian (Македонски)": "mk",
    "Polish (Polski)": "pl",
    "Romanian (Română)": "ro",
    "Russian (Русский)": "ru",
    "Serbian (Српски)": "sr",
    "Slovak (Slovenčina)": "sk",
    "Slovenian (Slovenščina)": "sl",
    "Ukrainian (Українська)": "uk",
    
    # Middle Eastern & Central Asian
    "Arabic (العربية)": "ar",
    "Armenian (Հայերեն)": "hy",
    "Azerbaijani (Azərbaycan)": "az",
    "Hebrew (עברית)": "he",
    "Kazakh (Қазақ)": "kk",
    "Pashto (پښتو)": "ps",
    "Persian (فارسی)": "fa",
    "Tajik (Тоҷикӣ)": "tg",
    "Turkish (Türkçe)": "tr",
    "Uzbek (Oʻzbek)": "uz",
    "Yiddish (ייִديש)": "yi",
    
    # South Asian
    "Bengali (বাংলা)": "bn",
    "Gujarati (ગુજરાતી)": "gu",
    "Hindi (हिन्दी)": "hi",
    "Kannada (ಕನ್ನಡ)": "kn",
    "Malayalam (മലയാളം)": "ml",
    "Marathi (मраठी)": "mr",
    "Nepali (नेपाली)": "ne",
    "Punjabi (ਪੰਜਾਬী)": "pa",
    "Sindhi (سنڌي)": "sd",
    "Sinhala (සිංহල)": "si",
    "Tamil (தமிழ்)": "ta",
    "Telugu (తెలుగు)": "te",
    "Urdu (اردو)": "ur",
    
    # East & Southeast Asian
    "Burmese (မြန်မာ)": "my",
    "Chinese Simplified (简体中文)": "zh-cn",
    "Indonesian (Bahasa Indonesia)": "id",
    "Japanese (日本語)": "ja",
    "Javanese (Jawa)": "jw",
    "Khmer (ខ្မэр)": "km",
    "Korean (한국어)": "ko",
    "Lao (лау)": "lo",
    "Malay (Bahasa Melayu)": "ms",
    "Mongolian (Монгол)": "mn",
    "Sundanese (Sunda)": "su",
    "Tagalog (Filipino)": "tl",
    "Thai (ไทย)": "th",
    "Vietnamese (Tiếng Việt)": "vi",
    
    # African
    "Amharic (አማርኛ)": "am",
    "Hausa": "ha",
    "Malagasy": "mg",
    "Shona (Chishona)": "sn",
    "Somali (Soomaali)": "so",
    "Swahili (Kiswahili)": "sw",
    "Yoruba (Yorùbá)": "yo",
    
    # Nordic
    "Danish (Dansk)": "da",
    "Finnish (Suomi)": "fi",
    "Norwegian (Norsk)": "no",
    "Swedish (Svenska)": "sv",
    
    # Other / Regional
    "Georgia (ქართული)": "ka",
    "Haitian Creole (Kreyòl)": "ht",
    "Hawaiian (ʻŌlelo Hawaiʻi)": "haw",
    "Maltese (Malti)": "mt",
    "Maori (Māori)": "mi"
}

# Sort alphabetically for user-friendly selectbox search
LANGUAGES = dict(sorted(LANGUAGES.items()))

# Initialize state machine variables
if "step" not in st.session_state:
    st.session_state.step = "upload"
if "video_id" not in st.session_state:
    st.session_state.video_id = None
if "uploaded_filename" not in st.session_state:
    st.session_state.uploaded_filename = None
if "uploaded_filepath" not in st.session_state:
    st.session_state.uploaded_filepath = None
if "final_video_bytes" not in st.session_state:
    st.session_state.final_video_bytes = None
if "final_srt_bytes" not in st.session_state:
    st.session_state.final_srt_bytes = None
if "processing_error" not in st.session_state:
    st.session_state.processing_error = None
if "params" not in st.session_state:
    st.session_state.params = {}
if "is_processing" not in st.session_state:
    st.session_state.is_processing = False
if "is_preparing" not in st.session_state:
    st.session_state.is_preparing = False
if "srt_blocks" not in st.session_state:
    st.session_state.srt_blocks = None


# Reset handler helper
def start_over():
    try:
        if "uploaded_filepath" in st.session_state and st.session_state.uploaded_filepath:
            if os.path.exists(st.session_state.uploaded_filepath):
                os.remove(st.session_state.uploaded_filepath)
        if st.session_state.get("video_id"):
            prev_file = os.path.join("temp_outputs", f"preview_{st.session_state.video_id}.jpg")
            if os.path.exists(prev_file):
                os.remove(prev_file)
    except Exception:
        pass
    st.session_state.step = "upload"
    st.session_state.video_id = None
    st.session_state.uploaded_filename = None
    st.session_state.uploaded_filepath = None
    st.session_state.final_video_bytes = None
    st.session_state.final_srt_bytes = None
    st.session_state.processing_error = None
    st.session_state.params = {}
    st.session_state.is_processing = False
    st.session_state.is_preparing = False
    st.session_state.srt_blocks = None
    
    # Force garbage collection to instantly reclaim memory back to OS
    import gc
    gc.collect()
    
    st.rerun()


# Modal Configuration Dialog
@st.dialog("Configure Subtitles", width="large")
def show_configure_dialog():
    if st.session_state.is_preparing:
        # Hover loader for transcription & translation step
        render_orbit_loader("Preparing Subtitles", "AI is transcribing and translating your video speech to compile subtitle text...")
        
        # Execute transcription/translation to get raw blocks
        if st.session_state.use_api:
            try:
                payload = {
                    "target_language": st.session_state.params["target_lang_code"],
                    "model_size": st.session_state.params["model_size_code"],
                    "segmentation_mode": st.session_state.params["segmentation_mode_code"],
                    "bilingual": st.session_state.params["bilingual"]
                }
                response = requests.post(f"{API_URL}/transcribe/{st.session_state.video_id}", data=payload, timeout=600)
                if response.status_code == 200:
                    res_data = response.json()
                    st.session_state.srt_blocks = res_data["blocks"]
                    
                    # Compile default SRT bytes
                    srt_content = compile_srt_content(st.session_state.srt_blocks)
                    st.session_state.final_srt_bytes = srt_content.encode("utf-8")
                    
                    st.session_state.is_preparing = False
                    st.rerun()
                else:
                    st.error(f"Failed to prepare subtitles: {response.text}")
                    if st.button("Close"):
                        st.session_state.is_preparing = False
                        st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
                if st.button("Close"):
                    st.session_state.is_preparing = False
                    st.rerun()
        else:
            # Standalone Local transcription/translation
            if LOCAL_ENGINE_AVAILABLE:
                try:
                    os.makedirs("temp_outputs", exist_ok=True)
                    safe_base = os.path.splitext(sanitize_filename(st.session_state.uploaded_filename))[0]
                    raw_srt_path = os.path.join("temp_outputs", f"{safe_base}_raw_{uuid.uuid4().hex}.srt")
                    trans_srt_path = os.path.join("temp_outputs", f"{safe_base}_trans_{uuid.uuid4().hex}.srt")
                    
                    transcribe_video(
                        st.session_state.uploaded_filepath, 
                        raw_srt_path, 
                        model_size=st.session_state.params["model_size_code"], 
                        segmentation_mode=st.session_state.params["segmentation_mode_code"]
                    )
                    translate_srt(
                        raw_srt_path, 
                        trans_srt_path, 
                        st.session_state.params["target_lang_code"], 
                        bilingual=st.session_state.params["bilingual"]
                    )
                    
                    st.session_state.srt_blocks = parse_srt(trans_srt_path)
                    
                    # Read final SRT bytes
                    with open(trans_srt_path, "r", encoding="utf-8") as f:
                        st.session_state.final_srt_bytes = f.read().encode("utf-8")
                        
                    # Cleanup
                    for srt_f in [raw_srt_path, trans_srt_path]:
                        if os.path.exists(srt_f):
                            os.remove(srt_f)
                            
                    st.session_state.is_preparing = False
                    st.rerun()
                except Exception as err:
                    st.error(f"Local subtitle preparation failed: {err}")
                    if st.button("Close"):
                        st.session_state.is_preparing = False
                        st.rerun()
            else:
                st.error("Local engine is not available.")
                if st.button("Close"):
                    st.session_state.is_preparing = False
                    st.rerun()
                    
    elif st.session_state.is_processing:
        # Hover loader for video hardcoding step
        render_orbit_loader("Generating Subtitled Video", "Burning styling and edited subtitle blocks into the final video file...")
        
        safe_base = os.path.splitext(sanitize_filename(st.session_state.uploaded_filename))[0]
        edited_srt_path = os.path.join("temp_outputs", f"{safe_base}_edited_{uuid.uuid4().hex}.srt")
        
        # Re-compile final SRT bytes from editor
        srt_content = compile_srt_content(st.session_state.srt_blocks)
        st.session_state.final_srt_bytes = srt_content.encode("utf-8")
        
        # Write to local file for standalone mode
        os.makedirs("temp_outputs", exist_ok=True)
        with open(edited_srt_path, "w", encoding="utf-8") as f:
            f.write(srt_content)
            
        if st.session_state.use_api:
            # API Mode hardcoding: upload edited SRT directly to /process_custom/{video_id}
            try:
                payload = {
                    "target_language": st.session_state.params["target_lang_code"],
                    "alignment": st.session_state.params["align_code"],
                    "font_size": st.session_state.params["size_code"],
                    "font_color": st.session_state.params["color_code"],
                    "model_size": st.session_state.params["model_size_code"],
                    "resolution_cap": st.session_state.params["resolution_cap_code"],
                    "segmentation_mode": st.session_state.params["segmentation_mode_code"],
                    "font_name": st.session_state.params["font_name"],
                    "border_style": st.session_state.params["border_style"],
                }
                if st.session_state.params.get("email"):
                    payload["email"] = st.session_state.params["email"]

                files = {"srt_file": ("edited.srt", st.session_state.final_srt_bytes, "text/plain")}
                response = requests.post(
                    f"{API_URL}/process_custom/{st.session_state.video_id}",
                    data=payload,
                    files=files,
                    timeout=30
                )
                if response.status_code == 200:
                    task_data = response.json()
                    task_id = task_data["task_id"]
                    
                    status = "queued"
                    poll_errors = 0
                    error_detail = None
                    
                    while status in ["queued", "processing", "uploaded"]:
                        time.sleep(1.5)
                        try:
                            status_resp = requests.get(f"{API_URL}/status/{task_id}", timeout=10)
                            if status_resp.status_code == 200:
                                poll_errors = 0
                                resp_json = status_resp.json()
                                status = resp_json["status"]
                                error_detail = resp_json.get("error")
                            else:
                                poll_errors += 1
                        except Exception:
                            poll_errors += 1
                        if poll_errors >= 10:
                            status = "failed"
                            error_detail = "Lost connection while polling server status."
                            break
                            
                    if status == "completed":
                        video_resp = requests.get(f"{API_URL}/download/{task_id}", timeout=120)
                        if video_resp.status_code == 200:
                            st.session_state.final_video_bytes = video_resp.content
                            st.session_state.is_processing = False
                            st.session_state.step = "download"
                            st.rerun()
                        else:
                            st.error(f"Failed to download subtitled video (HTTP {video_resp.status_code}).")
                            if st.button("Close"):
                                st.session_state.is_processing = False
                                st.rerun()
                    else:
                        st.error(f"Subtitle burning failed on the server: {error_detail or 'Unknown error'}")
                        if st.button("Close"):
                            st.session_state.is_processing = False
                            st.rerun()
                else:
                    st.error(f"Failed to start subtitle process: {response.text}")
                    if st.button("Close"):
                        st.session_state.is_processing = False
                        st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
                if st.button("Close"):
                    st.session_state.is_processing = False
                    st.rerun()
            finally:
                if os.path.exists(edited_srt_path):
                    try:
                        os.remove(edited_srt_path)
                    except Exception:
                        pass
        else:
            # Standalone mode hardcoding
            if LOCAL_ENGINE_AVAILABLE:
                try:
                    output_filepath = process_video(
                        st.session_state.uploaded_filepath,
                        st.session_state.params["target_lang_code"],
                        st.session_state.params["align_code"],
                        st.session_state.params["size_code"],
                        st.session_state.params["color_code"],
                        model_size=st.session_state.params["model_size_code"],
                        resolution_cap=st.session_state.params["resolution_cap_code"],
                        segmentation_mode=st.session_state.params["segmentation_mode_code"],
                        font_name=st.session_state.params["font_name"],
                        border_style=st.session_state.params["border_style"],
                        srt_path=edited_srt_path
                    )
                    
                    if output_filepath and os.path.exists(output_filepath):
                        with open(output_filepath, "rb") as f:
                            st.session_state.final_video_bytes = f.read()
                            
                        if st.session_state.params.get("email"):
                            send_standalone_email(
                                st.session_state.params["email"],
                                "completed",
                                st.session_state.uploaded_filename
                            )
                            
                        try:
                            os.remove(output_filepath)
                        except Exception:
                            pass
                            
                        st.session_state.is_processing = False
                        st.session_state.step = "download"
                        st.rerun()
                    else:
                        raise Exception("Local process engine failed to burn subtitles.")
                except Exception as err:
                    st.error(f"Subtitle processing failed: {err}")
                    if st.button("Close"):
                        st.session_state.is_processing = False
                        st.rerun()
                finally:
                    if os.path.exists(edited_srt_path):
                        try:
                            os.remove(edited_srt_path)
                        except Exception:
                            pass
            else:
                st.error("Local engine is not available.")
                if st.button("Close"):
                    st.session_state.is_processing = False
                    st.rerun()
                    
    else:
        # Standard configuration layout
        if st.session_state.srt_blocks is None:
            st.markdown('<div class="custom-card-header">Select Styling, Language & Accuracy</div>', unsafe_allow_html=True)
            
            col_font, col_size, col_color = st.columns(3)
            with col_font:
                FONTS = [
                    "Arial", 
                    "Arial Black", 
                    "Calibri", 
                    "Comic Sans MS", 
                    "Consolas", 
                    "Courier New", 
                    "Georgia", 
                    "Impact", 
                    "Tahoma", 
                    "Times New Roman", 
                    "Trebuchet MS", 
                    "Verdana"
                ]
                
                # Check option in session state to resolve selectbox closed state style
                default_font_preview = st.session_state.get("config_font_selectbox", "Arial")
                    
                # Setup wrapping container with dynamic font family inline styles
                st.markdown(f"""
                <style>
                div[data-testid="stSelectbox"]:has(label[id^="font-name"]) div[data-baseweb="select"] span,
                div[data-testid="stSelectbox"]:has(label[id^="font-name"]) div[data-baseweb="select"] input {{
                    font-family: '{default_font_preview}', sans-serif !important;
                }}
                </style>
                """, unsafe_allow_html=True)
                font_name = st.selectbox("Font Name:", options=FONTS, index=0, key="config_font_selectbox")
                
            with col_size:
                SIZES = {
                    "Small (16px)": 16,
                    "Medium (20px)": 20,
                    "Large (24px)": 24,
                    "Extra Large (32px)": 32
                }
                size_name = st.selectbox("Font Size:", options=list(SIZES.keys()), index=1)
                size_code = SIZES[size_name]
                
            with col_color:
                COLORS = {
                    "White": "&H00FFFFFF",
                    "Yellow": "&H0000FFFF",
                    "Cyan": "&H00FFFF00",
                    "Red": "&H000000FF",
                    "Green": "&H0000FF00",
                    "Blue": "&H00FF0000"
                }
                color_name = st.selectbox("Font Color:", options=list(COLORS.keys()), index=0)
                color_code = COLORS[color_name]
                
            # Full-width Style Preview Banner below Row 1
            st.markdown(f"""
            <div class="font-preview-banner">
                <span class="font-preview-sample" style="font-family: '{font_name}', sans-serif !important;">
                    {font_name} Style Preview
                </span>
            </div>
            """, unsafe_allow_html=True)
            
            col_align, col_style, col_lang = st.columns(3)
            with col_align:
                ALIGNMENTS = {
                    "Top Left": 7,
                    "Top Center": 8,
                    "Top Right": 9,
                    "Middle Left": 4,
                    "Middle Center": 5,
                    "Middle Right": 6,
                    "Bottom Left": 1,
                    "Bottom Center": 2,
                    "Bottom Right": 3
                }
                align_name = st.selectbox("Position:", options=list(ALIGNMENTS.keys()), index=7)
                align_code = ALIGNMENTS[align_name]
                
            with col_style:
                STYLES = {
                    "Standard Text Outline": "outline",
                    "Netflix-Style Bounding Box": "box"
                }
                style_name = st.selectbox("Subtitle Background Style:", options=list(STYLES.keys()), index=0)
                border_style = STYLES[style_name]
                
            with col_lang:
                target_lang_name = st.selectbox(
                    "Target Language:",
                    options=list(LANGUAGES.keys()),
                    index=list(LANGUAGES.keys()).index("English (Global)")
                )
                target_lang_code = LANGUAGES[target_lang_name]
                
            col_acc, col_res, col_seg = st.columns(3)
            with col_acc:
                ACCURACY_MODELS = {
                    "Fast / Standard Accuracy (Recommended)": "base",
                    "High Accuracy (Requires More RAM)": "small"
                }
                accuracy_name = st.selectbox("Accuracy:", options=list(ACCURACY_MODELS.keys()), index=0)
                model_size_code = ACCURACY_MODELS[accuracy_name]
                
            with col_res:
                RESOLUTIONS = {
                    "Original Resolution (Fastest)": "original",
                    "Standard HD (720p)": "720p",
                    "Mobile Optimized (480p)": "480p"
                }
                res_name = st.selectbox("Export Resolution:", options=list(RESOLUTIONS.keys()), index=0)
                resolution_cap_code = RESOLUTIONS[res_name]
                
            with col_seg:
                SEGMENTATIONS = {
                    "Line by Line": "line_by_line",
                    "Word by Word": "word_by_word"
                }
                seg_name = st.selectbox("Subtitle Timing Layout:", options=list(SEGMENTATIONS.keys()), index=0)
                segmentation_mode = SEGMENTATIONS[seg_name]
                
            st.divider()
            
            bilingual_selected = st.checkbox(
                "Bilingual Subtitles (Display Original Language + Translation Stacked)",
                value=False,
                help="Display both the original voice language and the translated language at the same time."
            )
            
            email_input = st.text_input(
                "Email Address for Notifications (Optional):",
                placeholder="Enter your email to receive a notification of download when complete.",
                help="Configure SMTP details in your environment variables to enable automated notifications."
            )
            
            st.divider()
            
            # Preview Frame
            st.markdown('<div class="custom-card-header">Instant Layout Preview</div>', unsafe_allow_html=True)
            with st.spinner("Generating styling preview frame..."):
                try:
                    if st.session_state.use_api:
                        params = {
                            "alignment": align_code,
                            "font_size": size_code,
                            "font_color": color_code,
                            "font_name": font_name,
                            "border_style": border_style
                        }
                        preview_resp = requests.get(f"{API_URL}/preview/{st.session_state.video_id}", params=params, timeout=30)
                        if preview_resp.status_code == 200:
                            st.image(preview_resp.content, caption="Approximate layout styling on first frame", use_container_width=True)
                        else:
                            st.warning("Preview frame could not be loaded from API.")
                    else:
                        if LOCAL_ENGINE_AVAILABLE:
                            preview_filename = f"preview_{st.session_state.video_id}.jpg"
                            preview_filepath = os.path.join("temp_outputs", preview_filename)
                            success = generate_subtitle_preview(
                                st.session_state.uploaded_filepath,
                                align_code,
                                size_code,
                                color_code,
                                preview_filepath,
                                font_name=font_name,
                                border_style=border_style
                            )
                            if success and os.path.exists(preview_filepath):
                                with open(preview_filepath, "rb") as f:
                                    st.image(f.read(), caption="Approximate layout styling on first frame", use_container_width=True)
                            else:
                                st.warning("Preview frame could not be generated locally.")
                except Exception as e:
                    st.warning(f"Preview rendering skipped: {e}")
                    
            if st.button("Prepare Subtitles & Open Editor", type="primary"):
                st.session_state.params = {
                    "target_lang_code": target_lang_code,
                    "align_code": align_code,
                    "size_code": size_code,
                    "color_code": color_code,
                    "model_size_code": model_size_code,
                    "resolution_cap_code": resolution_cap_code,
                    "segmentation_mode_code": segmentation_mode,
                    "font_name": font_name,
                    "border_style": border_style,
                    "bilingual": bilingual_selected,
                    "email": email_input.strip() if email_input.strip() != "" else None
                }
                st.session_state.is_preparing = True
                st.rerun()
        else:
            # Interactive Timeline Text Editor View
            st.markdown('<div class="custom-card-header">Interactive Subtitle Timeline Editor</div>', unsafe_allow_html=True)
            st.write("Double-click or edit any subtitle block's text below before generating the final video:")
            
            # Editor container
            editor_container = st.container()
            with editor_container:
                if not st.session_state.srt_blocks:
                    st.info("No speech was detected in this video. You can still proceed or upload another video.")
                for idx, block in enumerate(st.session_state.srt_blocks):
                    col_idx, col_time, col_field = st.columns([1, 2, 7])
                    with col_idx:
                        st.markdown(f"<strong style='color:#EDEAE3;'>#{block['index']}</strong>", unsafe_allow_html=True)
                    with col_time:
                        st.caption(block['timestamp'])
                    with col_field:
                        # Use text_area to preserve multi-line/bilingual subtitle formatting
                        st.session_state.srt_blocks[idx]["text"] = st.text_area(
                            label=f"Edit Subtitle Text #{block['index']}",
                            value=block["text"],
                            height=68,
                            key=f"srt_edit_{block['index']}_{idx}",
                            label_visibility="collapsed"
                        )
            
            st.divider()
            
            # Allow tweaking styling settings inside an expander
            with st.expander("Adjust styling or alignment settings"):
                col_font, col_size, col_color = st.columns(3)
                with col_font:
                    FONTS = [
                        "Arial", 
                        "Arial Black", 
                        "Calibri", 
                        "Comic Sans MS", 
                        "Consolas", 
                        "Courier New", 
                        "Georgia", 
                        "Impact", 
                        "Tahoma", 
                        "Times New Roman", 
                        "Trebuchet MS", 
                        "Verdana"
                    ]
                    # Setup wrapping container with dynamic font family inline styles for Edit settings
                    edit_font_preview = st.session_state.get("edit_font_selectbox", st.session_state.params["font_name"])
                    st.markdown(f"""
                    <style>
                    div[data-testid="stSelectbox"]:has(label[id^="font-name"]) div[data-baseweb="select"] span,
                    div[data-testid="stSelectbox"]:has(label[id^="font-name"]) div[data-baseweb="select"] input {{
                        font-family: '{edit_font_preview}', sans-serif !important;
                    }}
                    </style>
                    """, unsafe_allow_html=True)
                    font_name = st.selectbox("Font Name:", options=FONTS, index=FONTS.index(st.session_state.params["font_name"]), key="edit_font_selectbox")
                    st.session_state.params["font_name"] = font_name
                    
                with col_size:
                    SIZES = {
                        "Small (16px)": 16,
                        "Medium (20px)": 20,
                        "Large (24px)": 24,
                        "Extra Large (32px)": 32
                    }
                    reverse_sizes = {v: k for k, v in SIZES.items()}
                    size_name = st.selectbox("Font Size:", options=list(SIZES.keys()), index=list(SIZES.keys()).index(reverse_sizes[st.session_state.params["size_code"]]))
                    st.session_state.params["size_code"] = SIZES[size_name]
                    
                with col_color:
                    COLORS = {
                        "White": "&H00FFFFFF",
                        "Yellow": "&H0000FFFF",
                        "Cyan": "&H00FFFF00",
                        "Red": "&H000000FF",
                        "Green": "&H0000FF00",
                        "Blue": "&H00FF0000"
                    }
                    reverse_colors = {v: k for k, v in COLORS.items()}
                    default_color_code = st.session_state.params.get("color_code", "&H00FFFFFF")
                    if default_color_code not in reverse_colors:
                        default_color_code = "&H00FFFFFF"
                    color_name = st.selectbox("Font Color:", options=list(COLORS.keys()), index=list(COLORS.keys()).index(reverse_colors[default_color_code]))
                    color_code = COLORS[color_name]
                    st.session_state.params["color_code"] = color_code
                    
                # Full-width Style Preview Banner below Row 1 (Edit Settings)
                st.markdown(f"""
                <div class="font-preview-banner">
                    <span class="font-preview-sample" style="font-family: '{font_name}', sans-serif !important;">
                        {font_name} Style Preview
                    </span>
                </div>
                """, unsafe_allow_html=True)
                
                col_align, col_style, col_res = st.columns(3)
                with col_align:
                    ALIGNMENTS = {
                        "Top Left": 7,
                        "Top Center": 8,
                        "Top Right": 9,
                        "Middle Left": 4,
                        "Middle Center": 5,
                        "Middle Right": 6,
                        "Bottom Left": 1,
                        "Bottom Center": 2,
                        "Bottom Right": 3
                    }
                    reverse_align = {v: k for k, v in ALIGNMENTS.items()}
                    align_name = st.selectbox("Position:", options=list(ALIGNMENTS.keys()), index=list(ALIGNMENTS.keys()).index(reverse_align[st.session_state.params["align_code"]]))
                    st.session_state.params["align_code"] = ALIGNMENTS[align_name]
                    
                with col_style:
                    STYLES = {
                        "Standard Text Outline": "outline",
                        "Netflix-Style Bounding Box": "box"
                    }
                    reverse_styles = {v: k for k, v in STYLES.items()}
                    style_name = st.selectbox("Subtitle Background Style:", options=list(STYLES.keys()), index=list(STYLES.keys()).index(reverse_styles[st.session_state.params["border_style"]]))
                    st.session_state.params["border_style"] = STYLES[style_name]
                    
                with col_res:
                    RESOLUTIONS = {
                        "Original Resolution (Fastest)": "original",
                        "Standard HD (720p)": "720p",
                        "Mobile Optimized (480p)": "480p"
                    }
                    reverse_res = {v: k for k, v in RESOLUTIONS.items()}
                    res_name = st.selectbox("Export Resolution:", options=list(RESOLUTIONS.keys()), index=list(RESOLUTIONS.keys()).index(reverse_res[st.session_state.params["resolution_cap_code"]]))
                    st.session_state.params["resolution_cap_code"] = RESOLUTIONS[res_name]
                    
            st.divider()
            
            # Action Buttons
            edited_srt_bytes = compile_srt_content(st.session_state.srt_blocks).encode("utf-8")
            srt_only_filename = f"{os.path.splitext(sanitize_filename(st.session_state.uploaded_filename))[0]}_subtitles.srt"

            col_back, col_dl_only, col_go = st.columns(3)
            with col_back:
                if st.button("Reset & Start Over"):
                    st.session_state.srt_blocks = None
                    st.rerun()
            with col_dl_only:
                st.download_button(
                    label="Download Subtitles Only (.SRT)",
                    data=edited_srt_bytes,
                    file_name=srt_only_filename,
                    mime="text/plain",
                    on_click="ignore",
                    disabled=not bool(st.session_state.srt_blocks)
                )
            with col_go:
                if st.button("Generate Subtitled Video", type="primary"):
                    st.session_state.is_processing = True
                    st.rerun()


# Modal Download and share Dialog
@st.dialog("Download & Share Subtitled Video", width="large")
def show_download_dialog():
    st.markdown('<div class="custom-card-header">Your Output is Ready!</div>', unsafe_allow_html=True)
    
    # Subtitled video player
    if st.session_state.final_video_bytes:
        st.video(st.session_state.final_video_bytes)
        
        # Download buttons row
        col_dl_video, col_dl_srt = st.columns(2)
        
        with col_dl_video:
            output_filename = f"{os.path.splitext(sanitize_filename(st.session_state.uploaded_filename))[0]}_subtitled.mp4"
            st.download_button(
                label="Download Subtitled Video",
                data=st.session_state.final_video_bytes,
                file_name=output_filename,
                mime="video/mp4",
                on_click="ignore",
                type="primary"
            )
            
        with col_dl_srt:
            srt_data = st.session_state.final_srt_bytes or compile_srt_content(st.session_state.srt_blocks).encode("utf-8")
            srt_output_filename = f"{os.path.splitext(sanitize_filename(st.session_state.uploaded_filename))[0]}_subtitles.srt"
            st.download_button(
                label="Download Subtitles (.SRT)",
                data=srt_data,
                file_name=srt_output_filename,
                mime="text/plain",
                on_click="ignore",
                disabled=not bool(srt_data)
            )
    else:
        st.error("No completed file found in session memory.")
        
    st.divider()
    
    # Buttons for going back or resetting state
    col_back, col_reset = st.columns(2)
    with col_back:
        if st.button("Edit Styling Options"):
            st.session_state.final_video_bytes = None
            st.session_state.step = "configure"
            st.rerun()
            
    with col_reset:
        if st.button("Upload Another Video"):
            start_over()


# =========================================================================
# STATE MACHINE EXECUTION FLOW
# =========================================================================

# STEP 1: Upload Screen
if st.session_state.step == "upload":
    col_hero_left, col_hero_right = st.columns([1, 1.05], vertical_alignment="center")
    with col_hero_left:
        st.markdown('<div class="hero-title">Multilingual Video Subtitle Generator</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="hero-subtitle">Upload a video with speech, select your target translation language, and burn customized subtitles directly into your video file instantly.</div>',
            unsafe_allow_html=True
        )
    with col_hero_right:
        uploaded_file = st.file_uploader(
            "Choose a video file...", 
            type=["mp4", "mov", "avi", "mkv"],
            help="Upload your video file (MP4, MOV, AVI, or MKV)."
        )

    if st.session_state.use_api:
        st.success("Connected to backend API server.")

    if uploaded_file:
        if st.session_state.use_api:
            with st.spinner("Uploading video file to server..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    r = requests.post(f"{API_URL}/upload", files=files, timeout=120)
                    if r.status_code == 200:
                        res = r.json()
                        st.session_state.video_id = res["video_id"]
                        st.session_state.uploaded_filename = uploaded_file.name
                        st.session_state.step = "configure"
                        st.rerun()
                    else:
                        st.error(f"Upload failed (HTTP {r.status_code}): {r.text}")
                except Exception as e:
                    st.error(f"Error uploading file: {e}")
        else:
            # Standalone mode: save local file copy
            with st.spinner("Saving uploaded file locally..."):
                try:
                    st.session_state.video_id = str(uuid.uuid4())
                    st.session_state.uploaded_filename = uploaded_file.name
                    
                    os.makedirs("uploads", exist_ok=True)
                    file_ext = os.path.splitext(uploaded_file.name)[1].lower()
                    temp_filepath = os.path.join("uploads", f"standalone_{st.session_state.video_id}{file_ext}")
                    
                    with open(temp_filepath, "wb") as f:
                        f.write(uploaded_file.getvalue())
                        
                    st.session_state.uploaded_filepath = temp_filepath
                    st.session_state.step = "configure"
                    st.rerun()
                except Exception as e:
                    st.error(f"Error saving file: {e}")

# STEP 2: Customization Modal Dialog
elif st.session_state.step == "configure":
    st.markdown('<div class="hero-title">Multilingual Video Subtitle Generator</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-subtitle">Upload a video with speech, select your target translation language, and burn customized subtitles directly into your video file instantly.</div>',
        unsafe_allow_html=True
    )
    if st.session_state.use_api:
        st.success("Connected to backend API server.")
    st.divider()
    st.info("The customization options are open in the dialog popup overlay.")
    if st.button("Re-open Configuration Dialog", type="primary"):
        show_configure_dialog()
    else:
        show_configure_dialog()

# STEP 3: Success & Download Screen Modal Dialog
elif st.session_state.step == "download":
    st.markdown('<div class="hero-title">Multilingual Video Subtitle Generator</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-subtitle">Upload a video with speech, select your target translation language, and burn customized subtitles directly into your video file instantly.</div>',
        unsafe_allow_html=True
    )
    if st.session_state.use_api:
        st.success("Connected to backend API server.")
    st.divider()
    st.info("The finalized video is ready in the popup download overlay.")
    if st.button("Re-open Download & Share Dialog", type="primary"):
        show_download_dialog()
    else:
        show_download_dialog()


st.markdown(
    """
    <div class="app-footer">
        <div>Multilingual Video Subtitle Generator &bull; Developed by Muhammad Ubaid Raza</div>
        <div class="app-footer-links">
            <a href="https://github.com/UbaidRaza-jpg/Multilingual-Video-Subtitle-Generator" target="_blank">GitHub Repository</a>
            <a href="https://ubaidraza-jpg.github.io/portfolio/" target="_blank">Portfolio</a>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)
