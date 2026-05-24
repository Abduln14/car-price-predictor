# Premium CSS for CarValue Pro
CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Inter:wght@400;500&display=swap');

    :root {
        --primary: #6366f1;
        --primary-hover: #4f46e5;
        --bg-glass: rgba(255, 255, 255, 0.7);
        --border-glass: rgba(255, 255, 255, 0.3);
        --text-main: #1e293b;
        --text-muted: #64748b;
    }

    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }

    /* Main background */
    .stApp {
        background: radial-gradient(circle at top right, #f8fafc, #e2e8f0);
    }

    /* Glassmorphism sidebar */
    [data-testid="stSidebar"] {
        background-color: rgba(255, 255, 255, 0.5) !important;
        backdrop-filter: blur(10px);
        border-right: 1px solid var(--border-glass);
    }

    /* Custom Cards */
    .metric-card {
        background: var(--bg-glass);
        backdrop-filter: blur(12px);
        border: 1px solid var(--border-glass);
        border-radius: 20px;
        padding: 24px;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.07);
        transition: transform 0.3s ease;
        margin-bottom: 20px;
    }

    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.12);
    }

    .metric-title {
        color: var(--text-muted);
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        font-weight: 600;
        margin-bottom: 8px;
    }

    .metric-value {
        color: var(--text-main);
        font-size: 2.2rem;
        font-weight: 700;
        margin: 0;
    }

    .metric-delta {
        font-size: 0.9rem;
        font-weight: 500;
        margin-top: 4px;
    }

    /* Tab Customization */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: transparent;
    }

    .stTabs [data-baseweb="tab"] {
        height: 45px;
        background-color: var(--bg-glass);
        border-radius: 12px;
        padding: 0 24px;
        font-weight: 600;
        color: var(--text-muted);
        border: 1px solid var(--border-glass);
        transition: all 0.2s ease;
    }

    .stTabs [aria-selected="true"] {
        background-color: var(--primary) !important;
        color: white !important;
    }

    /* Button Styling */
    .stButton>button {
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 12px 24px;
        font-weight: 600;
        width: 100%;
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.2);
        transition: all 0.3s ease;
    }

    .stButton>button:hover {
        transform: scale(1.02);
        box-shadow: 0 6px 16px rgba(99, 102, 241, 0.3);
        background: linear-gradient(135deg, #4f46e5 0%, #4338ca 100%);
    }

    /* Input focus */
    .stSelectbox div[data-baseweb="select"] > div,
    .stNumberInput div[data-baseweb="input"] > div {
        border-radius: 12px !important;
        border-color: var(--border-glass) !important;
    }

    /* Status messages */
    .stAlert {
        border-radius: 16px;
        border: none;
        background-color: var(--bg-glass);
        backdrop-filter: blur(8px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    }
</style>
"""
