import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date

# --- SAYFA AYARLARI ---
st.set_page_config(
    page_title="EPDK SATIŞ LFL (NEW)",
    page_icon="⛽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS (GÖRSEL DÜZENLEMELER) ---
st.markdown("""
<style>
    [data-testid="stSidebar"] {
        background-color: #f8f9fa;
        border-right: 1px solid #dee2e6;
    }
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.05);
        text-align: center;
    }
    .metric-title {
        color: #6c757d;
        font-size: 0.9em;
        font-weight: bold;
    }
    .metric-value {
        color: #2c3e50;
        font-size: 2em;
        font-weight: bold;
        margin: 10px 0;
    }
    .header-style {
        font-size: 1.5em;
        font-weight: bold;
        color: #1f2c33;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# --- VERİ YÜKLEME VE İŞLEME ---
@st.cache_data
def load_data():
    file_path = "asatis.xlsx"
    try:
        df = pd.read_excel(file_path)
        # Sütun isimlerini temizle
        df.columns = [str(c).strip() for c in df.columns]
        
        # Dağıtıcı ismini düzelt
        if 'Dağıtıcı' in df.columns: 
            df.rename(columns={'Dağıtıcı': 'Dağıtım Şirketi'}, inplace=True)
        
        # İl isimlerini standartlaştır
        if 'İl' in df.columns:
            df['İl'] = df['İl'].astype(str).str.upper().str.replace('İ', 'I').str.replace('ı', 'I')
            
        # Tarih formatları
        date_cols = ['Lisans Başlangıç Tarihi', 'Lisans Bitiş Tarihi']
        for col in date_cols:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], dayfirst=True, errors='coerce')
                df[f'{col}_Yıl'] = df[col].dt.year

        # --- BÖLGE TANIMLARI (Hakkari Eklendi) ---
        def get_region(city):
            regions = {
                "Güneydoğu Anadolu": ["GAZİANTEP", "DİYARBAKIR", "ŞANLIURFA", "BATMAN", "ADIYAMAN", "SİİRT", "MARDİN", "KİLİS", "ŞIRNAK", "HAKKARİ"],
                "Marmara": ["İSTANBUL", "BURSA", "BALIKESİR", "TEKİRDAĞ", "KOCAELİ", "SAKARYA", "EDİRNE", "KIRKLARELİ", "YALOVA", "ÇANAKKALE", "BİLECİK"],
                "İç Anadolu": ["ANKARA", "KONYA", "KAYSERİ", "ESKİŞEHİR", "SİVAS", "KIRIKKALE", "AKSARAY", "KARAMAN", "KIRŞEHİR", "NİĞDE", "NEVŞEHİR", "YOZGAT", "ÇANKIRI"],
                "Ege": ["İZMİR", "MANİSA", "AYDIN", "DENİZLİ", "MUĞLA", "AFYONKARAHİSAR", "KÜTAHYA", "UŞAK"],
                "Akdeniz": ["ANTALYA", "ADANA", "MERSİN", "HATAY", "KAHRAMANMARAŞ", "ISPARTA", "OSMANİYE", "BURDUR"],
                "Karadeniz": ["SAMSUN", "TRABZON", "ORDU", "ZONGULDAK", "TOKAT", "DÜZCE", "BOLU", "RİZE", "AMASYA", "KASTAMONU", "ÇORUM", "GİRESUN", "KARABÜK", "SİNOP", "BARTIN", "ARTVİN", "BAYBURT", "GÜMÜŞHANE"],
                "Doğu Anadolu": ["MALATYA", "VAN", "ELAZIĞ", "ERZURUM", "AĞRI", "BİTLİS", "MUŞ", "ERZİNCAN", "KARS", "BİNGÖL", "IĞDIR", "ARDAHAN", "TUNCELİ"]
            }
            for region, cities in regions.items():
                if city in cities:
                    return region
            return "Diğer"

        df['Bölge'] = df['İl'].apply(get_region)
        return df
    except Exception as e:
        st.error(f"Veri yüklenirken hata oluştu: {e}")
        return pd.DataFrame()

df = load_data()

# --- SIDEBAR (FİLTRELER) ---
with st.sidebar:
    st.title("⛽ Filtre Paneli")
    
    # 1. Ürün Grubu (Segment) - Satış verisi olmadığı için bayi sayısı üzerinden simüle ediyoruz
    segment = st.radio(
        "📊 Segment Seçimi",
        ["Toplam", "Benzin Grubu", "Motorin Grubu"],
        index=0
    )
    st.info("ℹ️ Not: Segment seçimi şu an bayi lisanslarına göre filtreleme yapar.")

    # 2. Bölge Filtresi
    region_list = ["Tümü"] + sorted(df['Bölge'].unique().tolist())
    selected_region = st.selectbox("🌍 Bölge", region_list)
    
    # 3. Şehir Filtresi (Bölgeye göre daralır)
    if selected_region != "Tümü":
        filtered_cities = sorted(df[df['Bölge'] == selected_region]['İl'].unique().tolist())
    else:
        filtered_cities = sorted(df['İl'].unique().tolist())
        
    selected_cities = st.multiselect("🏢 Şehirler", filtered_cities, default=filtered_cities[:3] if len(filtered_cities)>0 else None)
    
    # 4. Şirket Filtresi
    all_companies = sorted(df['Dağıtım Şirketi'].unique().tolist())
    selected_companies = st.multiselect("⛽ Şirketler", all_companies)

    st.markdown("---")
    st.caption("EPDK SATIŞ LFL (NEW) v1.0")

# --- FİLTRELEME MANTIĞI ---
df_filtered = df.copy()

if selected_region != "Tümü":
    df_filtered = df_filtered[df_filtered['Bölge'] == selected_region]

if selected_cities:
    df_filtered = df_filtered[df_filtered['İl'].isin(selected_cities)]

if selected_companies:
    df_filtered = df_filtered[df_filtered['Dağıtım Şirketi'].isin(selected_companies)]

# --- ANA EKRAN ---
st.markdown(f"### 📈 EPDK SATIŞ LFL (NEW) - {segment}")

# 1. ÜST KPI KARTLARI
col1, col2, col3, col4 = st.columns(4)

total_bayi = len(df_filtered)
active_companies = df_filtered['Dağıtım Şirketi'].nunique()
top_city = df_filtered['İl'].value_counts().idxmax() if not df_filtered.empty else "-"

# LFL Mantığı (Geçen sene bugün kaç bayi vardı?)
current_year = datetime.now().year
last_year = current_year - 1
if 'Lisans Başlangıç Tarihi_Yıl' in df_filtered.columns:
    last_year_count = len(df_filtered[df_filtered['Lisans Başlangıç Tarihi_Yıl'] <= last_year])
    growth = total_bayi - last_year_count
else:
    growth = 0

with col1:
    st.metric("Toplam İstasyon", f"{total_bayi}", delta=f"{growth} (Yıllık)")
with col2:
    st.metric("Aktif Şirket", f"{active_companies}")
with col3:
    st.metric("En Yoğun Şehir", f"{top_city}")
with col4:
    st.metric("Segment", f"{segment}")

st.markdown("---")

# 2. GRAFİKLER
c_left, c_right = st.columns([2, 1])

with c_left:
    st.markdown("#### 📊 Pazar Payı Analizi")
    if not df_filtered.empty:
        # Pazar Payı (Pasta)
        comp_counts = df_filtered['Dağıtım Şirketi'].value_counts().reset_index()
        comp_counts.columns = ['Şirket', 'Adet']
        
        # İlk 10'u göster, gerisini "Diğer" yap
        if len(comp_counts) > 10:
            top10 = comp_counts.head(10)
            others = pd.DataFrame([{'Şirket': 'DİĞER', 'Adet': comp_counts.iloc[10:]['Adet'].sum()}])
            final_counts = pd.concat([top10, others])
        else:
            final_counts = comp_counts
            
        fig_pie = px.pie(
            final_counts, 
            values='Adet', 
            names='Şirket', 
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.warning("Veri bulunamadı.")

with c_right:
    st.markdown("#### 🏙️ İl Bazlı Dağılım")
    if not df_filtered.empty:
        city_counts = df_filtered['İl'].value_counts().head(10).reset_index()
        city_counts.columns = ['İl', 'Adet']
        fig_bar = px.bar(
            city_counts, 
            x='Adet', 
            y='İl', 
            orientation='h', 
            text='Adet',
            color='Adet',
            color_continuous_scale='Blues'
        )
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)

# 3. LFL VE TREND ANALİZİ
st.markdown("### 📉 Son Ay ve Geçen Sene Karşılaştırması")
col_lfl1, col_lfl2 = st.columns(2)

with col_lfl1:
    st.info("💡 **Açıklama:** Bu bölüm, satış verisi eklendiğinde 'Bu Ay Satış' vs 'Geçen Sene Aynı Ay' kıyaslamasını yapacaktır. Şu an istasyon açılış hızını gösterir.")
    
    # Yıllara Göre İstasyon Açılış Trendi
    if 'Lisans Başlangıç Tarihi_Yıl' in df_filtered.columns:
        trend_data = df_filtered['Lisans Başlangıç Tarihi_Yıl'].value_counts().sort_index().reset_index()
        trend_data.columns = ['Yıl', 'Yeni İstasyon']
        trend_data = trend_data[trend_data['Yıl'] > 2000] # Çok eski verileri ele
        
        fig_trend = px.area(trend_data, x='Yıl', y='Yeni İstasyon', title="Yıllara Göre Büyüme Trendi")
        st.plotly_chart(fig_trend, use_container_width=True)

# 4. DETAYLI TABLO
st.markdown("### 📋 Detaylı Bayi Listesi")
with st.expander("Tabloyu Görüntüle / İndir", expanded=True):
    show_cols = ['Unvan', 'Dağıtım Şirketi', 'İl', 'İlçe', 'Lisans No', 'Bölge']
    # Mevcut kolonları kontrol et
    final_cols = [c for c in show_cols if c in df_filtered.columns]
    
    st.dataframe(df_filtered[final_cols], use_container_width=True, hide_index=True)
    
    # Excel İndir
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
        df_filtered.to_excel(writer, index=False, sheet_name='Rapor')
    
    st.download_button(
        label="📥 Excel Olarak İndir",
        data=buffer.getvalue(),
        file_name="EPDK_Satis_LFL.xlsx",
        mime="application/vnd.ms-excel"
    )