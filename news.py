import streamlit as st

# Sayfa Ayarları
st.set_page_config(
    page_title="Uygulama Portalı",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- CSS TASARIM (CAFCAFLI & HAREKETLİ) ----------------
st.markdown("""
<style>
    /* Arka Plan - Mor Mavi Yeşil Gradyan Animasyonlu */
    .stApp {
        background: linear-gradient(-45deg, #4A00E0, #8E2DE2, #00b09b, #96c93d);
        background-size: 400% 400%;
        animation: gradient 10s ease infinite;
    }

    @keyframes gradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Başlık Stili */
    .main-header {
        text-align: center;
        padding: 1rem;
        margin-bottom: 2rem;
    }

    .main-header h1 {
        color: white;
        font-size: 3.5rem;
        font-weight: 800;
        text-shadow: 0 0 15px rgba(255,255,255,0.6);
        background: -webkit-linear-gradient(left, #fff, #f0f0f0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* Kart Tasarımı (Glassmorphism) */
    .card {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border-radius: 20px;
        padding: 30px;
        margin: 15px 0;
        border: 1px solid rgba(255, 255, 255, 0.3);
        transition: all 0.4s ease;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        height: 350px; /* Kart boyutu */
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        text-align: center;
    }

    /* Kart Hover Efekti */
    .card:hover {
        transform: translateY(-10px) scale(1.03);
        background: rgba(255, 255, 255, 0.25);
        border-color: #fff;
        box-shadow: 0 15px 40px rgba(0, 255, 200, 0.4); /* Neon parlama */
    }

    .card h3 {
        color: #ffffff;
        font-size: 1.5rem;
        font-weight: 900;
        margin-bottom: 15px;
        text-transform: uppercase;
        letter-spacing: 1px;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
    }

    .card p {
        color: #f1f1f1;
        font-size: 1.1rem;
        font-weight: 500;
        line-height: 1.5;
    }

    /* Buton Stili */
    .link-btn {
        display: inline-block;
        width: 100%;
        padding: 14px;
        margin-top: auto;
        background: linear-gradient(90deg, #11998e, #38ef7d);
        color: white !important;
        text-decoration: none !important;
        border-radius: 50px;
        font-weight: bold;
        font-size: 1.1rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        transition: 0.3s;
        border: 2px solid transparent;
    }

    .link-btn:hover {
        background: linear-gradient(90deg, #fff, #eee);
        color: #11998e !important;
        transform: scale(1.05);
        box-shadow: 0 0 25px rgba(255, 255, 255, 0.8);
        border: 2px solid #11998e;
    }

</style>
""", unsafe_allow_html=True)

# ---------------- İÇERİK VERİLERİ ----------------
projects = [
    {
        "name": "AKARYAKIT EPDK BAYİ ANALİZİ",
        "icon": "⛽",
        "desc": "EPDK Akaryakıt bayi raporunu otomatik analiz eder",
        "link": "https://akartakip.streamlit.app/"
    },
    {
        "name": "LK ANALİZ",
        "icon": "📊",
        "desc": "Detaylı Ülke Analizi",
        "link": "https://bolge11.streamlit.app/"
    },
    {
        "name": "LPG EPDK BAYİ ANALİZİ",
        "icon": "🔥",
        "desc": "EPDK Otogaz bayi raporunu otomatik analiz eder",
        "link": "https://lpgtakip.streamlit.app/"
    },
    {
        "name": "HABER",
        "icon": "📰",
        "desc": "Anahtar Kelimelere Göre Filtrelere Göre Haberleri Çıkarır",
        "link": "https://newslpg.streamlit.app/"
    },
    {
        "name": "EPDK LPG SEKTÖR ANALİZİ",
        "icon": "📈",
        "desc": "EPDK LPG sektör raporunu makina ögrenmesi ile analiz eder",
        "link": "https://pazarpayi.streamlit.app/"
    }
]

# ---------------- SAYFA DÜZENİ ----------------

st.markdown('<div class="main-header"><h1>🚀 KONTROL PANELİ</h1></div>', unsafe_allow_html=True)

# Grid yapısı: 3 Kolonlu
cols = st.columns(3)

for index, project in enumerate(projects):
    # index % 3 işlemi ile kartları sırasıyla 1, 2, 3. kolonlara dağıtıyoruz
    col = cols[index % 3]
    with col:
        st.markdown(f"""
        <div class="card">
            <div>
                <h3>{project['icon']}<br>{project['name']}</h3>
                <p>{project['desc']}</p>
            </div>
            <a href="{project['link']}" target="_blank" class="link-btn">GİRİŞ YAP</a>
        </div>
        """, unsafe_allow_html=True)

# Alt boşluk
st.markdown("<br><br>", unsafe_allow_html=True)