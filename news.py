import streamlit as st
import pandas as pd
import plotly.express as px
import re
import os

# --- SAYFA AYARLARI ---
st.set_page_config(
    page_title="Kurumsal Pazar Analizi",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Kurumsal Stil (CSS)
st.markdown("""
<style>
    .block-container {padding-top: 1rem; padding-bottom: 5rem;}
    h1 {font-size: 1.8rem; color: #1e293b;}
    h2 {font-size: 1.4rem; color: #334155; border-bottom: 1px solid #e2e8f0; padding-bottom: 10px;}
    .stTabs [data-baseweb="tab-list"] {gap: 10px;}
    .stTabs [data-baseweb="tab"] {height: 50px; white-space: pre-wrap; background-color: #f1f5f9; border-radius: 5px; color: #475569;}
    .stTabs [aria-selected="true"] {background-color: #ffffff; color: #2563eb; border: 1px solid #e2e8f0; border-bottom: none;}
</style>
""", unsafe_allow_html=True)

# --- SABİT VERİLER: BÖLGE TANIMLARI ---
BOLGE_TANIMLARI = {
    "EGE": ["ANTALYA", "BURDUR", "DENİZLİ", "MANİSA", "MUĞLA", "AYDIN", "ISPARTA", "İZMİR", "KÜTAHYA", "UŞAK"],
    "GÜNEYDOĞU": ["ADANA", "MERSİN", "GAZİANTEP", "KAHRAMANMARAŞ", "BATMAN", "ŞANLIURFA", "MARDİN", "ELAZIĞ", "DİYARBAKIR", "ADIYAMAN", "HATAY", "MALATYA", "MUŞ", "KARAMAN", "VAN", "OSMANİYE", "BİTLİS", "SİİRT", "ŞIRNAK", "BİNGÖL", "KİLİS"],
    "ORTA ANADOLU": ["ANKARA", "KONYA", "KAYSERİ", "ESKİŞEHİR", "YOZGAT", "KASTAMONU", "ZONGULDAK", "KARABÜK", "KIRIKKALE", "AFYONKARAHİSAR", "KIRŞEHİR", "NİĞDE", "NEVŞEHİR", "ÇANKIRI", "AKSARAY", "DÜZCE", "BOLU", "BARTIN"],
    "KARADENİZ": ["SİVAS", "SAMSUN", "ORDU", "SİNOP", "ÇORUM", "ERZURUM", "TRABZON", "AMASYA", "GİRESUN", "TOKAT", "KARS", "BAYBURT", "RİZE", "AĞRI", "ERZİNCAN", "ARTVİN", "IĞDIR", "ARDAHAN", "TUNCELİ", "GÜMÜŞHANE"],
    "MARMARA": ["İSTANBUL", "BALIKESİR", "BURSA", "SAKARYA", "EDİRNE", "BİLECİK", "ÇANAKKALE", "TEKİRDAĞ", "KIRKLARELİ", "KOCAELİ", "YALOVA"]
}

# --- YARDIMCI FONKSİYONLAR ---
def turkish_upper(s):
    charmap = {"i": "İ", "ı": "I", "ğ": "Ğ", "ü": "Ü", "ş": "Ş", "ö": "Ö", "ç": "Ç", "İ": "İ", "I": "I", "Ğ": "Ğ", "Ü": "Ü", "Ş": "Ş", "Ö": "Ö", "Ç": "Ç"}
    for char, replacement in charmap.items(): s = s.replace(char, replacement)
    return s.upper()

def get_region(city_name):
    city_upper = turkish_upper(str(city_name)).strip()
    for region, cities in BOLGE_TANIMLARI.items():
        if city_upper in cities: return region
    return "DİĞER"

def clean_turkish_number(x):
    if isinstance(x, str):
        clean_str = x.replace('.', '').replace(',', '.')
        try: return float(clean_str)
        except: return 0.0
    elif isinstance(x, (int, float)): return float(x)
    return 0.0

def parse_date_from_filename(filename):
    months = {'ocak':1,'subat':2,'mart':3,'nisan':4,'mayis':5,'haziran':6,'temmuz':7,'agustos':8,'eylul':9,'ekim':10,'kasim':11,'aralik':12,'şubat':2,'mayıs':5,'ağustos':8,'eylül':9,'kasım':11,'aralık':12}
    name = filename.lower().replace('.xlsx','').replace('.xls','')
    year_match = re.search(r'202[0-9]', name)
    if not year_match: return None
    year = int(year_match.group(0))
    month = 1
    for m_name, m_val in months.items():
        if m_name in name: month = m_val; break
    return pd.Timestamp(year=year, month=month, day=1)

def color_diff(val):
    if isinstance(val, (int, float)):
        color = '#16a34a' if val > 0 else '#dc2626' if val < 0 else 'black'
        return f'color: {color}; font-weight: bold;'
    return ''

@st.cache_data
def load_data_from_folder():
    """
    GitHub reposundaki veya lokal klasördeki .xlsx dosyalarını otomatik okur.
    """
    all_data = []
    # Mevcut klasördeki xlsx dosyalarını bul
    files = [f for f in os.listdir('.') if f.endswith('.xlsx') and not f.startswith('~$')]
    
    if not files:
        return pd.DataFrame()

    for filename in files:
        date_obj = parse_date_from_filename(filename)
        if date_obj is None: continue
        
        try:
            # Dosyayı oku
            xls = pd.ExcelFile(filename)
            for sheet in xls.sheet_names:
                try: df = pd.read_excel(filename, sheet_name=sheet, header=[2, 3])
                except: continue
                
                # Sütun Bulma
                lisans_col_idx = 1
                for idx, col in enumerate(df.columns):
                    c_s = " ".join([str(c) for c in col])
                    if "Unvan" in c_s or "Lisans" in c_s: lisans_col_idx = idx; break
                
                benzin_cols = [c for c in df.columns if "Benzin" in str(c[0])]
                motorin_cols = [c for c in df.columns if "Motorin" in str(c[0])]
                
                temp_df = pd.DataFrame()
                temp_df['Firma'] = df.iloc[:, lisans_col_idx].astype(str).str.strip()
                temp_df['Şehir'] = sheet.strip()
                temp_df['Bölge'] = get_region(sheet)
                temp_df['Tarih'] = date_obj
                
                b_sum = pd.Series(0.0, index=df.index)
                for c in benzin_cols: b_sum += df[c].apply(clean_turkish_number)
                m_sum = pd.Series(0.0, index=df.index)
                for c in motorin_cols: m_sum += df[c].apply(clean_turkish_number)
                
                temp_df['Benzin Grubu'] = b_sum
                temp_df['Motorin Grubu'] = m_sum
                temp_df['Toplam'] = b_sum + m_sum
                
                temp_df = temp_df[~temp_df['Firma'].str.contains("Toplam", case=False, na=False)]
                temp_df = temp_df[temp_df['Toplam'] > 0]
                all_data.append(temp_df)
        except Exception as e:
            st.error(f"Hata oluştu: {filename} - {e}")
            continue

    if all_data: return pd.concat(all_data, ignore_index=True)
    return pd.DataFrame()

# --- UYGULAMA AKIŞI ---

# Sidebar Başlığı
with st.sidebar:
    st.markdown('<div class="main-header">⛽ Pazar Analiz</div>', unsafe_allow_html=True)
    st.markdown("Veriler GitHub deposundan otomatik çekilmektedir.")
    st.divider()

# Dosyaları Otomatik Yükle
with st.spinner("Veriler veri tabanından okunuyor..."):
    df_master = load_data_from_folder()
    
if not df_master.empty:
    df_master = df_master.sort_values(by="Tarih")
    
    # --- FİLTRELER ---
    with st.sidebar:
        st.header("⚙️ Parametreler")
        region_list = sorted(list(df_master['Bölge'].unique()))
        if "DİĞER" in region_list: region_list.remove("DİĞER"); region_list.append("DİĞER")
        region_list.insert(0, "TÜRKİYE GENELİ (Tümü)")
        selected_region = st.selectbox("🌍 Bölge Seçimi", region_list)
        
        if selected_region == "TÜRKİYE GENELİ (Tümü)":
            city_options = sorted(list(df_master['Şehir'].unique()))
            city_options.insert(0, "TÜM TÜRKİYE (Toplam)")
        else:
            df_region_only = df_master[df_master['Bölge'] == selected_region]
            city_options = sorted(list(df_region_only['Şehir'].unique()))
            city_options.insert(0, f"{selected_region} GENELİ (Toplam)")
        
        selected_city_opt = st.selectbox("📍 İl / Detay", city_options)
        
        segment_options = ["Toplam", "Benzin Grubu", "Motorin Grubu"]
        selected_segment = st.selectbox("🛢️ Segment", segment_options)
        
        all_firms = df_master.groupby("Firma")['Toplam'].sum().sort_values(ascending=False).index.tolist()
        selected_companies = st.multiselect("🏢 Şirket Filtresi (Trend Grafiği İçin)", all_firms, default=all_firms[:5])
        
        metric_type = st.radio("Trend Görünümü:", ["Pazar Payı (%)", "Satış Miktarı (Ton)"])

    # --- VERİ HAZIRLAMA ---
    if "TÜM TÜRKİYE" in selected_city_opt:
        df_active = df_master.copy(); filter_title = "TÜRKİYE GENELİ"
    elif "GENELİ (Toplam)" in selected_city_opt:
        df_active = df_master[df_master['Bölge'] == selected_region].copy(); filter_title = f"{selected_region} BÖLGE TOPLAMI"
    else:
        df_active = df_master[df_master['Şehir'] == selected_city_opt].copy(); filter_title = selected_city_opt

    df_grouped = df_active.groupby(['Firma', 'Tarih'])[['Benzin Grubu', 'Motorin Grubu', 'Toplam']].sum().reset_index()
    target_col = selected_segment
    monthly_totals = df_grouped.groupby('Tarih')[target_col].transform('sum')
    df_grouped['Pazar Payı (%)'] = 0.0
    mask = monthly_totals > 0
    df_grouped.loc[mask, 'Pazar Payı (%)'] = (df_grouped.loc[mask, target_col] / monthly_totals.loc[mask]) * 100
    df_grouped['Satış Miktarı (Ton)'] = df_grouped[target_col]

    # --- LFL VERİSİNİ HAZIRLA (TÜM FİRMALAR İÇİN) ---
    last_date = df_grouped['Tarih'].max()
    prev_year_date = last_date - pd.DateOffset(years=1)
    
    cols = ['Firma', 'Satış Miktarı (Ton)', 'Pazar Payı (%)']
    df_curr = df_grouped[df_grouped['Tarih'] == last_date][cols].set_axis(['Firma', 'Ton (Bu Ay)', 'Pay (Bu Ay)'], axis=1)
    df_prev = df_grouped[df_grouped['Tarih'] == prev_year_date][cols].set_axis(['Firma', 'Ton (Geçen Yıl)', 'Pay (Geçen Yıl)'], axis=1)
    
    df_lfl = pd.merge(df_curr, df_prev, on="Firma", how="left").fillna(0)
    df_lfl['Fark Ton'] = df_lfl['Ton (Bu Ay)'] - df_lfl['Ton (Geçen Yıl)']
    df_lfl['Fark Pay'] = df_lfl['Pay (Bu Ay)'] - df_lfl['Pay (Geçen Yıl)']
    
    # --- ANA GÖVDE (SEKMELER) ---
    st.markdown(f"## 📊 {filter_title} - {selected_segment} Analizi")
    st.markdown(f"**Dönem:** {last_date.strftime('%B %Y')}")
    
    # Sekme Yapısı
    tab1, tab2, tab3 = st.tabs(["📈 Trend Analizi", "📊 Pazar Payı Değişimi", "📋 Detaylı Tablo"])

    # TAB 1: TREND GRAFİĞİ
    with tab1:
        if selected_companies:
            df_chart = df_grouped[df_grouped['Firma'].isin(selected_companies)]
            fig = px.line(df_chart, x='Tarih', y=metric_type, color='Firma', markers=True, color_discrete_sequence=px.colors.qualitative.Bold)
            fig.update_layout(legend=dict(orientation="h", y=1.1, x=0), height=450, template="plotly_white", hovermode="x unified", xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Lütfen soldan şirket seçiniz.")

    # TAB 2: PAZAR PAYI DEĞİŞİMİ
    with tab2:
        st.subheader("Kazananlar ve Kaybedenler (Puan Bazlı Değişim)")
        
        df_change_chart = df_lfl[df_lfl['Fark Pay'].abs() > 0.01].copy()
        df_change_chart['Durum'] = df_change_chart['Fark Pay'].apply(lambda x: 'Kazanan' if x > 0 else 'Kaybeden')
        df_change_chart = df_change_chart.sort_values(by='Fark Pay', ascending=True)
        
        if len(df_change_chart) > 30:
            top_gainers = df_change_chart.nlargest(15, 'Fark Pay')
            top_losers = df_change_chart.nsmallest(15, 'Fark Pay')
            df_change_chart = pd.concat([top_losers, top_gainers])
            df_change_chart = df_change_chart.sort_values(by='Fark Pay', ascending=True)
        
        fig_bar = px.bar(
            df_change_chart, 
            x="Fark Pay", 
            y="Firma", 
            color="Durum",
            orientation='h',
            text_auto='.2f',
            color_discrete_map={'Kazanan': '#2ecc71', 'Kaybeden': '#e74c3c'},
            title=f"{last_date.strftime('%B %Y')} vs {prev_year_date.strftime('%B %Y')} Pazar Payı Puan Değişimi"
        )
        
        fig_bar.update_layout(
            yaxis={'categoryorder':'total ascending'},
            xaxis_title="Pazar Payı Puan Değişimi",
            yaxis_title="",
            height=max(500, len(df_change_chart) * 25),
            template="plotly_white"
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # TAB 3: DETAYLI TABLO (LFL)
    with tab3:
        st.subheader("Dönemsel Performans Tablosu")
        
        df_table = df_lfl.sort_values(by='Ton (Bu Ay)', ascending=False).reset_index(drop=True)
        df_table.index += 1
        
        st.dataframe(
            df_table.style.format({
                'Ton (Bu Ay)': "{:,.2f}", 'Pay (Bu Ay)': "{:.2f}%",
                'Ton (Geçen Yıl)': "{:,.2f}", 'Pay (Geçen Yıl)': "{:.2f}%",
                'Fark Ton': "{:+,.2f}", 'Fark Pay': "{:+.2f}"
            }).map(color_diff, subset=['Fark Ton', 'Fark Pay']),
            use_container_width=True, height=700,
            column_config={"Firma": st.column_config.TextColumn("Şirket", width="medium")}
        )

else:
    st.warning("⚠️ GitHub deposunda veri dosyası (xlsx) bulunamadı. Lütfen 'kasim2024.xlsx' gibi dosyaların repoda yüklü olduğundan emin olun.")
