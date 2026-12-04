import html
import io
import json
import os
import re
import uuid
import zipfile
from datetime import date
from pathlib import Path

import qrcode
import streamlit as st

st.set_page_config(
    page_title="Geleceğe İz Bırak • Kiraz Anadolu Lisesi 10/C",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="auto",
)

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "data" / "activities.json"
TREES_FILE = ROOT / "data" / "trees.json"
VIDEO_DIR = ROOT / "media" / "videos"
IMAGE_DIR = ROOT / "media" / "images"
DOCS_DIR = ROOT / "media" / "docs"
LOGO_PATH = ROOT / "assets" / "logo.png"

VIDEO_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)
(ROOT / "data").mkdir(parents=True, exist_ok=True)

THEMES = [
    {
        "id": "tema1",
        "no": "01",
        "ad": "Tema 1 – Sorumluluk ve İyilik Hâli",
        "iz": "İyilik İzi",
        "simge": "🔗",
        "donem": "23–27 Kasım 2026",
        "ozet": "İyilik Zinciri, Teşekkür Kutusu ve Sağlıklı Yaşam Dedektifleri ile okul içi dayanışma.",
        "amac": "Öğrencilerin dayanışma, nezaket, aidiyet, sorumluluk ve okul yaşamına olumlu katkı becerilerini geliştirmek.",
        "etkinlikler": [
            "Etkinlik 1: İyilik Zinciri – Bir İyilik, Bin Gülümseme (Renkli kâğıt şeritleri, Teşekkür Kutusu)",
            "Etkinlik 2: Sağlıklı Yaşam Dedektifleri (4 gözlem grubu, okul imkânları analizi ve en az 1 öneri uygulaması)",
        ],
        "adimlar": [
            "Her öğrenci kimseyi ifşa etmeden küçük ve gerçekçi bir iyilik hedefi seçer.",
            "Hedefler renkli şeritlere yazılarak sınıfın İyilik Zinciri oluşturulur ve panoda sergilenir.",
            "Koridora konan Teşekkür Kutusu ile haftalık isimsiz teşekkür notları paylaşılır.",
            "Dedektif grupları çevre, dinlenme, hareket ve iletişim alanlarını gözlemleyip çözüm önerisi uygular.",
        ],
        "kanit": "İyilik Zinciri panosu, Teşekkür Kutusu not sayısı, 10/C Sağlıklı Okul Gözlem Raporu ve öncesi-sonrası fotoğraflar.",
    },
    {
        "id": "tema2",
        "no": "02",
        "ad": "Tema 2 – Sağlıklı Yaşamda Hareket",
        "iz": "Adım İzi",
        "simge": "👣",
        "donem": "30 Kasım – 11 Aralık 2026",
        "ozet": "10/C Hareket Festivali, Okul Hareket Haritası ve Ders Arası 5 Dakika akran liderliği.",
        "amac": "Hareketi günlük yaşamın doğal, güvenli, eğlenceli ve kapsayıcı bir parçası olarak desteklemek.",
        "etkinlikler": [
            "Etkinlik 3: 10/C Hareket Festivali (4 istasyon: denge/koordinasyon, zekâ-hareket, takım iş birliği, ritim)",
            "Etkinlik 4: Okulumuzun Hareket Haritası (Güvenli yürüyüş rotaları, QR'lı dijital harita)",
            "Etkinlik 5: Ders Arası 5 Dakika (Ekipmansız esneme-nefes molaları ve diğer sınıflara akran tanıtımı)",
        ],
        "adimlar": [
            "Beden eğitimi öğretmeni eşliğinde güvenli bahçe/salon alanında 4 istasyon kurulur.",
            "Hız veya güç yarışı yerine katılım, sunuculuk ve zaman tutma gibi eşdeğer rollerle herkes katılır.",
            "Okul krokisi üzerinde güvenli yürüyüş ve mola alanları işaretlenerek Hareket Haritası hazırlanır.",
            "Oturarak da yapılabilen 5 dakikalık mola kartları hazırlanıp gönüllü öğrencilerle diğer sınıflara tanıtılır.",
        ],
        "kanit": "Hareket istasyonları, isimsiz katılım sayımı, Okul Hareket Haritası, mola kartı seti ve sunum videosu.",
    },
    {
        "id": "tema3",
        "no": "03",
        "ad": "Tema 3 – YeşilFest",
        "iz": "Paylaşım İzi",
        "simge": "🚩",
        "donem": "14–31 Aralık 2026",
        "ozet": "Bilgi yarışması, Karar Labirenti, akran eğitimi stantları ve QR İz Avı.",
        "amac": "Sağlıklı yaşam mesajlarını festival, akran öğrenmesi ve okul topluluğuna açık etkinliklerle yaygınlaştırmak.",
        "etkinlikler": [
            "Etkinlik 6: 10/C YeşilFest – Sağlıklı Yaşam Şenliği (4 stant, Karar Labirenti, QR İz Avı ve İz Pasaportu)",
            "Etkinlik 7: Bir Sınıf, Bir Festival Videosu (1–2 dakikalık kısa tanıtım filmi)",
        ],
        "adimlar": [
            "4 stant kurulur: Bilgi Yarışması, Karar Labirenti, Çevrimdışı/Akıl Oyunları ve Yeşil Sahne.",
            "Ziyaretçiler kâğıt İz Pasaportu ile 6 istasyonu gezip QR görevlerini tamamlar.",
            "Korkutucu veya suçlayıcı dil kullanılmadan pozitif alternatifler sunulur.",
            "Etkinlik sonunda ziyaretçilerden 2 soruluk isimsiz geri bildirim alınır.",
        ],
        "kanit": "Stant materyalleri, ziyaretçi ve sınıf sayısı, geri bildirim özeti ve festival videosu.",
    },
    {
        "id": "tema4",
        "no": "04",
        "ad": "Tema 4 – Geleceğe İz Bırak",
        "iz": "Yeşil İz",
        "simge": "🌿",
        "donem": "4–22 Ocak 2027 (Dikim: 11 Kas 2026 – May 2027)",
        "ozet": "Dere Kenarı Yeşil Koridor fidan dikimi, Tohumdan Yarınlara köşesi, 2036 Zaman Kapsülü ve Miras Devri.",
        "amac": "Öğrencilerin geleceğe yönelik olumlu hedefler geliştirmelerini ve okulda/ilçede sürdürülebilir, kalıcı bir iz bırakmalarını sağlamak.",
        "etkinlikler": [
            "Etkinlik 8: Dere Kenarı Yeşil Koridor (Kiraz) – '[N] Ağaç, [N] Söz' Kampanyası",
            "Etkinlik 9: Tohumdan Yarınlara – 10/C Yeşil Yaşam Köşesi",
            "Etkinlik 10: 2036 Yılına Mektup (Zaman Kapsülü)",
            "Etkinlik 11: Miras Devri (9. sınıflara devir töreni)",
        ],
        "adimlar": [
            "Resmî izinler alınarak Kiraz ilçesinde dere kenarına yerli türler (Kızılağaç, Söğüt, Çınar vb.) dikilir.",
            "Her ağaca 10/C-01 gibi numara verilir ve sağlıklı yaşam sözü eşleştirilir; Mart ve Mayıs'ta yaşama oranı ölçülür.",
            "Okul içinde bitki köşesi oluşturulur ve 2036 mezuniyet buluşması için zaman kapsülü hazırlanır.",
            "Proje sonunda bitki köşesi, ağaç takip dosyası ve oyun kütüphanesi 9. sınıflara devredilir.",
        ],
        "kanit": "Kurum izinleri, numaralı ağaç takip çizelgesi, yaşama oranı raporu, zaman kapsülü ve devir tutanağı.",
    },
    {
        "id": "tema5",
        "no": "05",
        "ad": "Tema 5 – Sağlıklı Yaşamda Sanat",
        "iz": "Renk İzi",
        "simge": "🎨",
        "donem": "8–19 Şubat 2027",
        "ozet": "QR kodlu Konuşan Sergi ve Bir Mesaj, Bir Sahne Forum Tiyatrosu.",
        "amac": "Sanatı yaratıcı ifade, akran paylaşımı ve sağlıklı yaşam farkındalığı için kullanmak.",
        "etkinlikler": [
            "Etkinlik 12: Sağlıklı Yaşamın Renkleri – Konuşan Sergi (QR kodlu sesli/yazılı açıklamalar)",
            "Etkinlik 13: Bir Mesaj, Bir Sahne – Forum Tiyatrosu (5–7 dakikalık etkileşimli kısa drama)",
        ],
        "adimlar": [
            "Öğrenciler resim, afiş, fotoğraf, şiir veya kısa metin türlerinde özgün eserler üretir.",
            "Her eserin yanına yerleştirilen QR kod, eserin sesli/yazılı açıklamasını açar.",
            "Forum Tiyatrosu'nda oyun ikinci kez oynanırken izleyiciler 'dur' diyerek farklı bir sağlıklı seçim dener.",
        ],
        "kanit": "Öğrenci sanat sergisi, QR kodlu dijital sergi sayfası, drama senaryosu ve izleyici geri bildirimi.",
    },
    {
        "id": "tema6",
        "no": "06",
        "ad": "Tema 6 – Dijital Denge",
        "iz": "Denge İzi",
        "simge": "⚖️",
        "donem": "22–26 Şubat 2027",
        "ozet": "Çevrimdışı Kulüp, Telefonsuz Masa Köşeleri ve Dijital Denge Sözleşmesi.",
        "amac": "Öğrencilerin teknoloji kullanımını yasaklarla değil, bilinçli ve amaçlı seçimlerle yönetmelerini desteklemek.",
        "etkinlikler": [
            "Etkinlik 14: Bir Saat Telefonsuz, Bir Saat Hayatın İçinde (Çevrimdışı Kulüp & Telefonsuz Masa Köşeleri)",
            "Etkinlik 15: Dijital Denge Sözleşmesi ('Teknolojiyi Biz Yönetiriz' panosu ve 3 kişisel hedef)",
        ],
        "adimlar": [
            "Gönüllü katılımla sınıfta ve ilçe ortak alanlarında masa oyunu, kitap, bulmaca ve sohbet köşeleri kurulur.",
            "Telefonlar zorla toplanmaz, kimsenin ekran süresi sorgulanmaz.",
            "Her öğrenci kendisi için 3 küçük ve ulaşılabilir dijital denge hedefi belirleyip bir hafta sonra değerlendirir.",
        ],
        "kanit": "Çevrimdışı oyun kütüphanesi envanteri, Telefonsuz Masa Köşesi fotoğrafları ve toplu hedef sonuçları.",
    },
]
THEME_MAP = {t["id"]: t for t in THEMES}

PHASES = [
    ("1 · Hazırlık ve Başlangıç", "19 Ekim – 13 Kasım 2026", "Ön test, ekipler, logo/slogan ve ilk fidan dikimi"),
    ("2 · Altı Tema Uygulaması", "23 Kasım 2026 – 26 Şubat 2027", "Sınıf, okul ve ilçe düzeyinde 6 tema etkinlikleri"),
    ("3 · Değerlendirme", "1 – 5 Mart 2027", "Son test, yaşama oranı ölçümü ve etki infografiği"),
    ("4 · İl Finali & Miras", "15 Mart – Mayıs 2027", "Kapanış filmi, il finali ve 9. sınıflara miras devri"),
]

ROADMAP_STEPS = [
    ["1. Başlangıç", "7–13 Kasım 2026", "Proje tanıtımı, başlangıç anketi, 7 öğrenci ekibinin kurulması, logo/slogan oylaması"],
    ["2. İlk Dikim", "11–13 Kasım 2026", "Millî Ağaçlandırma Günü – Dere Kenarı Yeşil Koridor ilk fidan dikimi ve numaralandırma"],
    ["3. Kimlik & QR", "16–20 Kasım 2026", "İz Haritası panosu, afişler ve KVKK dostu QR altyapısının kurulması"],
    ["4. Tema 1", "23–27 Kasım 2026", "İyilik Zinciri, Teşekkür Kutusu ve Sağlıklı Yaşam Dedektifleri gözlem raporu"],
    ["5. Tema 2", "30 Kas–11 Ara 2026", "10/C Hareket Festivali, Okul Hareket Haritası ve Ders Arası 5 Dakika"],
    ["6. Tema 3", "14–31 Aralık 2026", "YeşilFest, Karar Labirenti, QR İz Avı ve Festival Tanıtım Videosu"],
    ["7. Tema 4 & Bildirge", "4–22 Ocak 2027", "Bitki köşesi, 2036 Zaman Kapsülü, ağaç ilk izleme ve Kiraz Gençlik Bildirgesi"],
    ["8. Tema 5", "8–19 Şubat 2027", "Konuşan Sergi (QR sesli/yazılı) ve Forum Tiyatrosu"],
    ["9. Tema 6", "22–26 Şubat 2027", "Çevrimdışı Kulüp, Telefonsuz Masa Köşeleri ve Dijital Denge Sözleşmesi"],
    ["10. Ölçüm & Final", "Mart–Mayıs 2027", "Bitiş anketi, yaşama oranı raporu, 90 sn kapanış filmi ve 9. sınıflara Miras Devri"],
]

DEFAULT_WORD_SUMMARY = {
    "okul": "Kiraz Anadolu Lisesi",
    "takim": "Kiraz fedaileri",
    "tema": "İyilik bulaşıcıdır (Tema 1 – Sorumluluk ve İyilik Hâli)",
    "tarih": "23–27 / 11 / 2026",
    "hedef_kitle": "Kiraz Anadolu Lisesi Öğrencileri ve Öğretmenleri",
    "duzenleyen": "Zerrin SAÇAN",
    "uygulayan": "10/C Sınıfı Öğrencileri",
    "etkinlik_adi": "İyilik Zinciri – Bir İyilik, Bin Gülümseme",
    "amac": "Öğrencilerin dayanışma, nezaket, aidiyet, sorumluluk ve okul yaşamına olumlu katkı becerilerini geliştirmek.",
    "malzemeler": "Renkli kâğıt şeritleri, kalem, pano veya ip, yapıştırıcı, görev kartları.",
    "basamaklar": [
        "Sınıfta etkinliğin amacı açıklanarak küçük ve gerçekçi iyilik davranışları görünür kılındı.",
        "Her öğrenci başkasının mahremiyetini ihlal etmeden bir iyilik hedefi seçip renkli şeritlere yazdı (isim zorunlu tutulmadı).",
        "Şeritler birbirine eklenerek sınıfın İyilik Zinciri oluşturuldu ve okulda sergilendi.",
        "Sınıfa/koridora Teşekkür Kutusu kondu; öğrenci ve öğretmenler isimsiz teşekkür notları bıraktı.",
    ],
    "kanit": "Sınıf/koridor panosu, iyilik hedefi kartları, Teşekkür Kutusu not sayısı ve kısa etkinlik değerlendirmesi.",
}

PAGES = {
    "ana": "🏠 Ana Sayfa & İz Haritası",
    "tema1": "🔗 Tema 1: İyilik İzi",
    "tema2": "👣 Tema 2: Adım İzi",
    "tema3": "🚩 Tema 3: Paylaşım İzi",
    "tema4": "🌿 Tema 4: Yeşil İz",
    "tema5": "🎨 Tema 5: Renk İzi",
    "tema6": "⚖️ Tema 6: Denge İzi",
    "agac": "🌳 Dere Kenarı Yeşil Koridor",
    "qr": "📱 QR Kod Merkezi",
    "ogretmen": "👩‍🏫 Öğretmen Haftalık Ekleme",
    "gizlilik": "🔒 Hakkında & KVKK",
}


def get_teacher_pin() -> str:
    try:
        return str(st.secrets.get("TEACHER_PIN", "Ne.len88"))
    except Exception:
        return "Ne.len88"


def load_json(path: Path, default):
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default
    return default


def save_json(path: Path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def safe_filename(name: str) -> str:
    stem, ext = os.path.splitext(name)
    stem = re.sub(r"[^a-zA-Z0-9_-]+", "_", stem).strip("_") or "medya"
    return f"{stem}_{uuid.uuid4().hex[:6]}{ext.lower()}"


def make_qr_bytes(url: str) -> bytes:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=3,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0F4C29", back_color="#FFFFFF")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()



def get_sapling_photo() -> Path | None:
    for cand in [
        IMAGE_DIR / "fidan_hazirlik.jpg",
        IMAGE_DIR / "WhatsApp Image 2026-12-01 at 00.43.03 (3).jpeg",
        ROOT / "assets" / "fidan_hazirlik.jpg",
    ]:
        if cand.exists():
            return cand
    return None

def render_html_table(headers: list[str], rows: list[list[str]]):
    th_html = "".join(f"<th>{html.escape(str(h))}</th>" for h in headers)
    tr_html = ""
    for r in rows:
        tds = "".join(f"<td>{html.escape(str(cell))}</td>" for cell in r)
        tr_html += f"<tr>{tds}</tr>"
    table_html = f"""
    <div class="yesilay-table-wrap">
        <table class="yesilay-table">
            <thead><tr>{th_html}</tr></thead>
            <tbody>{tr_html}</tbody>
        </table>
    </div>
    """
    st.markdown(table_html, unsafe_allow_html=True)


def render_theme_plan_box(theme_id: str):
    t = THEME_MAP.get(theme_id)
    if not t:
        return
    with st.container(border=True):
        st.markdown(f"### 📋 Tema Planı: {t['simge']} {t['iz']}")
        st.markdown(f'<span class="yesilay-badge">📅 {html.escape(t["donem"])}</span>', unsafe_allow_html=True)
        st.markdown(f"**Amaç:** {t['amac']}")
        st.markdown("**Planlanan Etkinlikler:**")
        for et in t["etkinlikler"]:
            st.markdown(f"- {et}")
        st.markdown("**Uygulama Adımları:**")
        for idx, adim in enumerate(t["adimlar"], 1):
            st.markdown(f"{idx}. {adim}")
        st.markdown(f"**Beklenen Ürün / Kanıt:** {t['kanit']}")


def render_word_summary_box(word_data: dict | None = None):
    wd = word_data or DEFAULT_WORD_SUMMARY
    with st.container(border=True):
        st.markdown("### 📄 Etkinlik ve Farkındalık Raporu")
        st.caption("T.C. Millî Eğitim Bakanlığı • İzmir Yeşilay Sağlıklı Yaşam Ligi")
        c1, c2 = st.columns(2)
        c1.markdown(f"**Okul:** {wd.get('okul', '-')}")
        c1.markdown(f"**Takım Adı:** {wd.get('takim', '-')}")
        c1.markdown(f"**Tarih:** {wd.get('tarih', '-')}")
        c2.markdown(f"**Tema:** {wd.get('tema', '-')}")
        c2.markdown(f"**Düzenleyen:** {wd.get('duzenleyen', '-')}")
        c2.markdown(f"**Uygulayan:** {wd.get('uygulayan', '-')}")
        st.markdown(f"**Etkinlik:** {wd.get('etkinlik_adi', '-')}")
        st.markdown(f"**Amaç:** {wd.get('amac', '-')}")
        if wd.get("basamaklar"):
            st.markdown("**Uygulama Basamakları:**")
            for idx, b in enumerate(wd["basamaklar"], 1):
                st.markdown(f"{idx}. {b}")
        st.markdown(f"**Beklenen Ürün/Kanıt:** {wd.get('kanit', '-')}")


def render_activity_media_only(act: dict):
    st.markdown(f'<span class="yesilay-badge">{html.escape(act.get("hafta", ""))} · {html.escape(act.get("iz_adi", ""))}</span>', unsafe_allow_html=True)
    st.subheader(act.get("baslik", "Etkinlik"))
    if act.get("aciklama"):
        st.write(act["aciklama"])

    videos = act.get("videolar", [])
    images = act.get("resimler", [])
    docs = act.get("dokumanlar", [])

    if videos:
        for v_rel in videos:
            v_path = ROOT / v_rel
            if v_path.exists():
                st.video(str(v_path))
            else:
                st.info(f"Video dosyası henüz depoya yüklenmemiş: `{v_rel}`")

    if images:
        cols = st.columns(min(2, len(images)))
        for idx, img_rel in enumerate(images):
            img_path = ROOT / img_rel
            with cols[idx % len(cols)]:
                if img_path.exists():
                    st.image(str(img_path), use_container_width=True)
                else:
                    st.info(f"Görsel bulunamadı: `{img_rel}`")

    if docs:
        for d_rel in docs:
            d_path = ROOT / d_rel
            if d_path.exists():
                with open(d_path, "rb") as df:
                    st.download_button(
                        label=f"📄 Word / Rapor İndir ({d_path.name})",
                        data=df.read(),
                        file_name=d_path.name,
                        key=f"doc_{act.get('id', '')}_{d_path.name}",
                    )


def render_activity_with_plan(act: dict):
    with st.container(border=True):
        col_media, col_plan = st.columns([1.2, 1], gap="large")
        with col_media:
            render_activity_media_only(act)
        with col_plan:
            if act.get("word_ozet"):
                render_word_summary_box(act["word_ozet"])
            else:
                render_theme_plan_box(act.get("tema_id", "tema1"))


def navigate_to(page_key: str):
    st.query_params["sayfa"] = page_key
    st.session_state["_pending_nav"] = page_key
    st.rerun()


def _on_sidebar_nav():
    chosen = st.session_state["nav_radio"]
    st.session_state["active_page"] = chosen
    st.session_state["quick_nav_select"] = chosen
    st.query_params["sayfa"] = chosen


def _on_quick_nav():
    chosen = st.session_state["quick_nav_select"]
    st.session_state["active_page"] = chosen
    st.session_state["nav_radio"] = chosen
    st.query_params["sayfa"] = chosen


# --- İzmir Yeşilay Sağlıklı Yaşam Ligi Ortak Tasarım & Tam Açık Tema CSS ---
st.markdown(
    """
    <style>
    /* Genel sayfa ve metin kontrastlari */
    html, body, .stApp, [data-testid="stAppViewContainer"], .main {
        background-color: #F4F8F5 !important;
        color: #142419 !important;
    }
    [data-testid="stHeader"] {
        background-color: #F4F8F5 !important;
        border-bottom: 1px solid #DCE8DF;
    }
    [data-testid="stSidebar"] {
        background-color: #E8F2EB !important;
        border-right: 1px solid #CFE2D4;
    }
    [data-testid="stSidebar"] * {
        color: #12281A !important;
    }
    .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
        color: #0F4C29 !important;
    }
    .stApp p, .stApp li, .stApp label, .stApp span, .stApp div {
        color: #1A2B20;
    }
    /* Expander karanlik tema bozulmasini tamamen engelle */
    [data-testid="stExpander"], [data-testid="stExpander"] details, [data-testid="stExpander"] summary {
        background-color: #FFFFFF !important;
        color: #0F4C29 !important;
        border-color: #C9DFCE !important;
        border-radius: 10px !important;
    }
    [data-testid="stExpander"] summary:hover {
        background-color: #EDF6EF !important;
    }
    [data-testid="stExpander"] summary p {
        color: #0F4C29 !important;
        font-weight: 600 !important;
    }
    /* Kartlar ve Metrikler */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CFE2D4 !important;
        border-radius: 12px !important;
        box-shadow: 0 2px 6px rgba(15, 76, 41, 0.04);
    }
    [data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CFE2D4 !important;
        border-radius: 10px !important;
        padding: 0.75rem 1rem !important;
    }
    [data-testid="stMetricValue"] {
        color: #157A3D !important;
        font-weight: 700 !important;
    }
    [data-testid="stMetricLabel"] {
        color: #355240 !important;
    }
    /* Hero ve Rozetler */
    .yesilay-hero {
        background: linear-gradient(135deg, #0F4C29 0%, #157A3D 100%);
        padding: 1.4rem 1.75rem;
        border-radius: 14px;
        margin-bottom: 1rem;
        box-shadow: 0 4px 12px rgba(15, 76, 41, 0.12);
    }
    .yesilay-hero h1, .yesilay-hero p, .yesilay-hero span, .yesilay-hero div {
        color: #FFFFFF !important;
    }
    .yesilay-badge {
        display: inline-block;
        background-color: #E3F1E7 !important;
        color: #0F4C29 !important;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 0.4rem;
    }
    .kvkk-banner {
        background-color: #E6F3EA !important;
        color: #0F4C29 !important;
        border-left: 4px solid #157A3D;
        padding: 0.65rem 1rem;
        border-radius: 8px;
        font-size: 0.92rem;
        margin-bottom: 1rem;
    }
    .kvkk-banner strong {
        color: #0F4C29 !important;
    }
    /* Ozel HTML Tablolar (st.dataframe yerine asla kararmaz) */
    .yesilay-table-wrap {
        width: 100%;
        overflow-x: auto;
        border-radius: 10px;
        border: 1px solid #CFE2D4;
        background-color: #FFFFFF;
        margin-bottom: 1rem;
    }
    .yesilay-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.93rem;
        background-color: #FFFFFF !important;
    }
    .yesilay-table thead tr {
        background-color: #157A3D !important;
    }
    .yesilay-table th {
        color: #FFFFFF !important;
        text-align: left;
        padding: 0.7rem 0.9rem;
        font-weight: 600;
    }
    .yesilay-table td {
        color: #1A2B20 !important;
        padding: 0.65rem 0.9rem;
        border-bottom: 1px solid #E5EFE7;
        vertical-align: top;
    }
    .yesilay-table tbody tr:nth-child(even) {
        background-color: #F7FBF8 !important;
    }
    /* Buton ve Form Kontrastlari */
    button[kind="primary"] {
        background-color: #157A3D !important;
        color: #FFFFFF !important;
        border: none !important;
    }
    button[kind="primary"] * {
        color: #FFFFFF !important;
    }
    button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: #157A3D !important;
        border: 1px solid #157A3D !important;
    }
    button[kind="secondary"] * {
        color: #157A3D !important;
    }
    input, textarea, select {
        background-color: #FFFFFF !important;
        color: #142419 !important;
    }
    /* Video olcekleme (tum Streamlit surumlerinde kesin boyut siniri) */
    .stApp [data-testid="stVideo"],
    .stApp [data-testid="stElementContainer"]:has(video) {
        max-width: 540px !important;
        margin: 0.4rem auto !important;
    }
    .stApp [data-testid="stElementContainer"] video,
    .stApp [data-testid="stVideo"] video,
    .stApp video {
        height: 460px !important;
        max-height: 460px !important;
        width: auto !important;
        max-width: 100% !important;
        margin: 0 auto !important;
        display: block !important;
        object-fit: contain !important;
        border-radius: 10px !important;
        background-color: #101A14 !important;
    }


    /* st.info, st.success, st.warning, st.error ve acilir menu kontrastlari */
    [data-testid="stAlert"], [data-testid="stNotification"] {
        background-color: #E8F3EC !important;
        color: #142419 !important;
        border: 1px solid #B7D6C0 !important;
        border-left: 4px solid #157A3D !important;
        border-radius: 10px !important;
    }
    [data-testid="stAlert"] *, [data-testid="stNotification"] * {
        color: #142419 !important;
    }
    [data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #142419 !important;
        border-color: #B7D6C0 !important;
    }
    [data-baseweb="select"] * {
        color: #142419 !important;
    }
    [data-baseweb="popover"] ul, [role="listbox"] {
        background-color: #FFFFFF !important;
        color: #142419 !important;
    }
    [role="option"] {
        background-color: #FFFFFF !important;
        color: #142419 !important;
    }
    [role="option"]:hover {
        background-color: #E8F3EC !important;
    }
    /* Mobil / Karekod ziyaretcileri icin duyarli tasarim */
    @media (max-width: 768px) {
        .main .block-container {
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
            padding-top: 1rem !important;
        }
        .yesilay-hero {
            padding: 1rem 1rem !important;
            text-align: center !important;
        }
        .yesilay-hero h1 {
            font-size: 1.32rem !important;
            line-height: 1.25 !important;
        }
        [data-testid="stImage"] {
            display: flex;
            justify-content: center;
        }
        .stApp [data-testid="stElementContainer"] video,
        .stApp [data-testid="stVideo"] video,
        .stApp video {
            height: 340px !important;
            max-height: 340px !important;
        }
        .yesilay-table-wrap {
            -webkit-overflow-scrolling: touch;
        }
        .yesilay-table {
            font-size: 0.84rem !important;
        }
        .yesilay-table th, .yesilay-table td {
            padding: 0.5rem 0.6rem !important;
        }
        button {
            min-height: 44px !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Query param navigation for static QR codes ---
qp_page = st.query_params.get("sayfa", "ana")
if qp_page not in PAGES:
    qp_page = "ana"

if "_pending_nav" in st.session_state:
    target = st.session_state.pop("_pending_nav")
    if target not in PAGES:
        target = "ana"
    st.session_state["active_page"] = target
    st.session_state["nav_radio"] = target
    st.session_state["quick_nav_select"] = target
elif "active_page" not in st.session_state:
    st.session_state["active_page"] = qp_page
    st.session_state["nav_radio"] = qp_page
    st.session_state["quick_nav_select"] = qp_page

selected_key = st.session_state["active_page"]

with st.sidebar:
    if LOGO_PATH.exists():
        st.image(str(LOGO_PATH), width=150)
    st.markdown("### Geleceğe İz Bırak")
    st.caption("Kiraz Anadolu Lisesi • 10/C | İzmir Yeşilay Sağlıklı Yaşam Ligi (2026–2027)")

    page_keys = list(PAGES.keys())
    st.radio(
        "Bölümler",
        options=page_keys,
        key="nav_radio",
        format_func=lambda k: PAGES[k],
        on_change=_on_sidebar_nav,
    )

    st.divider()
    st.markdown("🏫 [Kiraz Anadolu Lisesi](https://kirazal.meb.k12.tr/)  \n🔗 [İzmir Yeşilay Sağlıklı Yaşam Ligi](https://izmiryesilaysaglikliyasamligi.com/)")
    st.caption("🔒 Bu sitede kişisel veri, çerez veya konum takibi toplanmaz.")

activities = load_json(DATA_FILE, [])
trees = load_json(TREES_FILE, [])

# --- Yeşilay Ortak Hero Üst Alanı ---
h_col1, h_col2 = st.columns([1.25, 5], vertical_alignment="center")
with h_col1:
    if LOGO_PATH.exists():
        st.image(str(LOGO_PATH), width=150)
with h_col2:
    st.markdown(
        """
        <div class="yesilay-hero">
            <div style="font-size:0.85rem; opacity:0.9; letter-spacing:0.5px;">İZMİR YEŞİLAY SAĞLIKLI YAŞAM LİGİ · 2026–2027 · KİRAZ ANADOLU LİSESİ</div>
            <h1 style="margin:0.2rem 0 0.3rem 0; font-size:1.85rem;">GELECEĞE İZ BIRAK — 10/C</h1>
            <div style="font-size:1.02rem; font-style:italic;">“Daha sağlıklı, daha güçlü yarınlar.” · Sağlıklı birey, güçlü gelecek, bilinçli toplum.</div>
            <div style="margin-top:0.45rem; font-size:0.9rem;">🏫 <a href="https://kirazal.meb.k12.tr/" target="_blank" style="color:#E3F6E8; text-decoration:underline;">Kiraz Anadolu Lisesi Resmî Sitesi</a> &nbsp;|&nbsp; 🔗 <a href="https://izmiryesilaysaglikliyasamligi.com/" target="_blank" style="color:#E3F6E8; text-decoration:underline;">İzmir Yeşilay Sağlıklı Yaşam Ligi</a></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="kvkk-banner">🔒 <strong>KVKK Dostu Dijital Portfolyo:</strong> Bu sayfada öğrenci adı, kimlik bilgisi, çerez veya ziyaretçi takibi bulunmaz. Tüm içerikler okul onaylıdır.</div>',
    unsafe_allow_html=True,
)

# Mobilde yan menuyu acmadan tek dokunusla bolum gecisi
qn_col1, qn_col2 = st.columns([3, 1], vertical_alignment="bottom")
with qn_col1:
    st.selectbox(
        "📱 Hızlı Menü (Bölümler)",
        options=page_keys,
        format_func=lambda k: PAGES[k],
        key="quick_nav_select",
        on_change=_on_quick_nav,
    )
with qn_col2:
    if selected_key != "ana":
        if st.button("🏠 Ana Sayfa", use_container_width=True, key="quick_home_btn"):
            navigate_to("ana")


# --- Page Routing ---
if selected_key == "ana":
    total_acts = len(activities)
    total_videos = sum(len(a.get("videolar", [])) for a in activities)
    total_imgs = sum(len(a.get("resimler", [])) for a in activities)
    alive_trees = sum(1 for t in trees if t.get("durum") == "Canlı")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Yayınlanan Etkinlik", total_acts)
    k2.metric("Etkinlik Videosu", total_videos)
    k3.metric("Etkinlik Fotoğrafı", total_imgs)
    k4.metric("Dere Kenarı Canlı Fidan", f"{alive_trees} / {len(trees)}")

    st.markdown("#### 📅 10 Adımlı Yıllık Uygulama Takvimi")
    render_html_table(["Adım", "Dönem", "Çalışma"], ROADMAP_STEPS)

    st.markdown("#### 📄 İlk Etkinlik Videosu ve Etkinlik Raporu")
    home_col_vid, home_col_word = st.columns([1.15, 1], gap="large")
    with home_col_vid:
        with st.container(border=True):
            if activities:
                render_activity_media_only(activities[0])
            else:
                st.info("Henüz etkinlik eklenmedi.")
    with home_col_word:
        render_word_summary_box(DEFAULT_WORD_SUMMARY)

    st.markdown("#### 🧩 İki Dönem, Altı Tema")
    t_cols = st.columns(3)
    for idx, t in enumerate(THEMES):
        count = sum(1 for a in activities if a.get("tema_id") == t["id"])
        with t_cols[idx % 3]:
            with st.container(border=True):
                st.markdown(f'<span class="yesilay-badge">Tema {t["no"]} · {html.escape(t["donem"])}</span>', unsafe_allow_html=True)
                st.markdown(f"### {t['simge']} {t['iz']}")
                st.markdown(f"**{t['ad']}**")
                st.write(t["ozet"])
                st.caption(f"📁 Eklenen içerik: **{count}**")
                if st.button("Temayı İncele →", key=f"go_{t['id']}", use_container_width=True):
                    navigate_to(t["id"])

    st.divider()
    st.subheader("🎬 Tüm Haftalık Etkinlikler ve Tema Planları")
    if not activities:
        st.info("Henüz etkinlik eklenmedi. Öğretmen panelinden ilk içeriği ekleyebilirsiniz.")
    else:
        for act in reversed(activities):
            render_activity_with_plan(act)

elif selected_key in THEME_MAP:
    t = THEME_MAP[selected_key]
    st.subheader(f"{t['simge']} {t['ad']} ({t['iz']})")
    st.markdown(f'<span class="yesilay-badge">📅 Önerilen Uygulama Dönemi: {html.escape(t["donem"])}</span>', unsafe_allow_html=True)
    st.divider()

    filtered = [a for a in activities if a.get("tema_id") == selected_key]
    if not filtered:
        col_empty, col_plan = st.columns([1.2, 1], gap="large")
        with col_empty:
            if selected_key == "tema4" and get_sapling_photo():
                with st.container(border=True):
                    st.image(str(get_sapling_photo()), caption="10/C Dere Kenarı Yeşil Koridor için hazırlanan fidanlarımız", use_container_width=True)
            else:
                st.info(
                    "Bu tema için henüz video veya fotoğraf eklenmedi. "
                    "Etkinlik tamamlandığında **👩‍🏫 Öğretmen Haftalık Ekleme** sekmesinden yükleyebilirsiniz."
                )
        with col_plan:
            render_theme_plan_box(selected_key)
    else:
        for act in reversed(filtered):
            render_activity_with_plan(act)

elif selected_key == "agac":
    st.subheader("🌳 Dere Kenarı Yeşil Koridor — Ağaç Takip Çizelgesi")
    st.write(
        "Kiraz ilçesinde yerli türlerle oluşturulan **10/C Yeşil Koridoru** fidanları isimsiz numaralarla takip edilir. "
        "Her fidan için tek cümlelik bir sağlıklı yaşam sözü kaydedilir."
    )

    sapling_img = get_sapling_photo()
    if sapling_img:
        with st.container(border=True):
            _, s_mid, _ = st.columns([1, 2.2, 1])
            with s_mid:
                st.image(str(sapling_img), caption="10/C Dere Kenarı Yeşil Koridor dikimi için hazırlanan fidanlarımız", use_container_width=True)

    col_list, col_plan = st.columns([1.35, 1], gap="large")
    with col_list:
        if trees:
            tree_rows = [
                [t.get("agac_no", ""), t.get("tur", ""), t.get("dikim_tarihi", ""), t.get("durum", ""), t.get("soz", "")]
                for t in trees
            ]
            render_html_table(["Ağaç No", "Ağaç Adı / Tür", "Dikim Tarihi", "Durum", "Sağlıklı Yaşam Sözü"], tree_rows)
        else:
            st.info("Henüz ağaç kaydı bulunmuyor.")

        with st.container(border=True):
            st.markdown("#### 👩‍🏫 Ağaç ve Söz Ekle / Çıkar (Öğretmen Yönetimi)")
            tree_pin = st.text_input("Öğretmen Erişim Kodu", type="password", key="tree_pin")
            if tree_pin != get_teacher_pin():
                if tree_pin:
                    st.error("Hatalı erişim kodu.")
                st.caption("Ağaç eklemek veya çıkarmak için öğretmen erişim kodunu girin.")
            else:
                st.success("Doğrulama başarılı.")
                with st.form("add_tree_form", clear_on_submit=True):
                    st.markdown("**➕ Yeni Ağaç ve Söz Ekle**")
                    next_num = f"10/C-{len(trees) + 1:02d}"
                    agac_no = st.text_input("Ağaç Numarası", value=next_num)
                    agac_tur = st.text_input("Ağaç Adı / Tür", placeholder="Örn: Kızılağaç (Alnus glutinosa)")
                    dikim_tar = st.text_input("Dikim Tarihi", value=date.today().strftime("%d.%m.%Y"))
                    agac_durum = st.selectbox("Durum", ["Canlı", "Bakımda", "Yenilenecek"])
                    agac_soz = st.text_input("Verilen Sağlıklı Yaşam Sözü", placeholder="Örn: Her gün 15 dakika yürüyüş yapacağım.")
                    add_tree_btn = st.form_submit_button("Ağacı ve Sözü Ekle", type="primary")

                if add_tree_btn:
                    if not agac_tur.strip() or not agac_soz.strip():
                        st.error("Lütfen ağaç adını ve verilen sözü yazın.")
                    else:
                        trees.append({
                            "agac_no": agac_no.strip(),
                            "tur": agac_tur.strip(),
                            "dikim_tarihi": dikim_tar.strip(),
                            "durum": agac_durum,
                            "soz": agac_soz.strip(),
                        })
                        save_json(TREES_FILE, trees)
                        st.success(f"{agac_no} eklendi!")
                        st.rerun()

                if trees:
                    st.markdown("---")
                    st.markdown("**🗑️ Kayıtlı Ağaç / Söz Çıkar**")
                    del_options = [f"{i} | {t['agac_no']} – {t['tur']} ({t['soz'][:40]}...)" for i, t in enumerate(trees)]
                    del_choice = st.selectbox("Çıkarılacak Kaydı Seçin", options=del_options)
                    if st.button("Seçili Ağacı Çıkar", type="secondary"):
                        del_idx = int(del_choice.split(" | ")[0])
                        removed = trees.pop(del_idx)
                        save_json(TREES_FILE, trees)
                        st.warning(f"{removed['agac_no']} kaydı çıkarıldı.")
                        st.rerun()

    with col_plan:
        render_theme_plan_box("tema4")

elif selected_key == "qr":
    st.subheader("📱 Statik QR Kod Merkezi (Bölüm 17)")
    st.write(
        "Her pano ve tema için statik, reklamsız ve takipçisiz QR kodları PNG olarak indirip okul panolarına asabilirsiniz."
    )
    base_url = st.text_input(
        "Yayınlanan Site Adresi (URL)",
        value="https://kirazanadolulisesiyesilay10c.streamlit.app",
        help="Örn: https://kirazanadolulisesiyesilay10c.streamlit.app",
    ).rstrip("/")

    qr_targets = [
        ("Ana Sayfa (İz Haritası Panosu)", f"{base_url}/?sayfa=ana", "qr_ana_sayfa.png"),
        ("Tema 1 – İyilik İzi", f"{base_url}/?sayfa=tema1", "qr_tema1_iyilik.png"),
        ("Tema 2 – Adım İzi (Hareket)", f"{base_url}/?sayfa=tema2", "qr_tema2_hareket.png"),
        ("Tema 3 – Paylaşım İzi (YeşilFest)", f"{base_url}/?sayfa=tema3", "qr_tema3_yesilfest.png"),
        ("Tema 4 – Yeşil İz (Geleceğe İz Bırak)", f"{base_url}/?sayfa=tema4", "qr_tema4_yesil.png"),
        ("Tema 5 – Renk İzi (Konuşan Sergi)", f"{base_url}/?sayfa=tema5", "qr_tema5_sanat.png"),
        ("Tema 6 – Denge İzi (Dijital Denge)", f"{base_url}/?sayfa=tema6", "qr_tema6_dijital.png"),
        ("Dere Kenarı Yeşil Koridor", f"{base_url}/?sayfa=agac", "qr_agac_takip.png"),
    ]

    q_cols = st.columns(4)
    for idx, (label, target_url, fname) in enumerate(qr_targets):
        png_bytes = make_qr_bytes(target_url)
        with q_cols[idx % 4]:
            with st.container(border=True):
                st.image(png_bytes, use_container_width=True)
                st.markdown(f"**{label}**")
                st.caption(target_url)
                st.download_button(
                    label="PNG İndir",
                    data=png_bytes,
                    file_name=fname,
                    mime="image/png",
                    key=f"dl_{fname}",
                    use_container_width=True,
                )

elif selected_key == "ogretmen":
    st.subheader("👩‍🏫 Öğretmen Haftalık Video, Resim & Rapor Ekleme Paneli")
    st.write(
        "Haftalık etkinlik videolarını (`.mp4`), fotoğraflarını (`.jpg`, `.png`) ve isteğe bağlı Word etkinlik raporunu (`.docx`) buradan ekleyebilirsiniz. "
        "KVKK gereği öğrenci tam adları veya izinsiz yüz görüntüleri yüklemeyiniz."
    )

    pin_input = st.text_input("Öğretmen Erişim Kodu", type="password", key="admin_pin")
    if pin_input != get_teacher_pin():
        if pin_input:
            st.error("Hatalı erişim kodu.")
        st.info("Devam etmek için öğretmen erişim kodunu girin.")
    else:
        st.success("Doğrulama başarılı. Yeni haftalık içerik ekleyebilirsiniz.")
        with st.form("weekly_upload_form", clear_on_submit=True):
            tema_choice = st.selectbox(
                "Tema Seçin",
                options=[t["id"] for t in THEMES],
                format_func=lambda tid: f"{THEME_MAP[tid]['ad']} ({THEME_MAP[tid]['iz']})",
            )
            hafta_str = st.text_input("Hafta / Tarih Aralığı", value=f"Hafta {len(activities) + 1} • {date.today().strftime('%d.%m.%Y')}")
            baslik_str = st.text_input("Etkinlik Başlığı", placeholder="Örn: Etkinlik 6: 10/C YeşilFest Hazırlıkları")
            aciklama_str = st.text_area("Kısa Açıklama (İsimsiz)", placeholder="Etkinliğin amacı ve öne çıkan çıktılar...")
            up_videos = st.file_uploader("Video Yükle (.mp4, .mov, .webm)", type=["mp4", "mov", "webm"], accept_multiple_files=True)
            up_images = st.file_uploader("Fotoğraf / Afiş Yükle (.jpg, .jpeg, .png, .webp)", type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True)
            up_docs = st.file_uploader("Etkinlik Rapor Dosyası Ekle (.docx, isteğe bağlı)", type=["docx"], accept_multiple_files=True)
            submitted = st.form_submit_button("Etkinliği Yayınla", type="primary")

        if submitted:
            if not baslik_str.strip():
                st.error("Lütfen bir etkinlik başlığı girin.")
            elif not up_videos and not up_images and not up_docs:
                st.error("Lütfen en az bir video, fotoğraf veya Word dosyası seçin.")
            else:
                saved_vids = []
                for vf in up_videos or []:
                    fname = safe_filename(vf.name)
                    out_p = VIDEO_DIR / fname
                    with open(out_p, "wb") as f:
                        f.write(vf.getbuffer())
                    saved_vids.append(f"media/videos/{fname}")

                saved_imgs = []
                for imf in up_images or []:
                    fname = safe_filename(imf.name)
                    out_p = IMAGE_DIR / fname
                    with open(out_p, "wb") as f:
                        f.write(imf.getbuffer())
                    saved_imgs.append(f"media/images/{fname}")

                saved_docs = []
                for df_file in up_docs or []:
                    fname = safe_filename(df_file.name)
                    out_p = DOCS_DIR / fname
                    with open(out_p, "wb") as f:
                        f.write(df_file.getbuffer())
                    saved_docs.append(f"media/docs/{fname}")

                t_info = THEME_MAP[tema_choice]
                new_entry = {
                    "id": f"act-{uuid.uuid4().hex[:6]}",
                    "tema_id": tema_choice,
                    "tema_adi": t_info["ad"],
                    "iz_adi": t_info["iz"],
                    "hafta": hafta_str.strip(),
                    "baslik": baslik_str.strip(),
                    "aciklama": aciklama_str.strip(),
                    "videolar": saved_vids,
                    "resimler": saved_imgs,
                    "dokumanlar": saved_docs,
                    "tarih": date.today().isoformat(),
                }
                activities.append(new_entry)
                save_json(DATA_FILE, activities)
                st.success(f"'{baslik_str}' başarıyla eklendi!")
                st.rerun()

        st.divider()
        st.markdown("#### 💾 Kalıcı Yedekleme (GitHub Senkronizasyonu)")
        st.caption(
            "Streamlit Cloud üzerinde eklediğiniz etkinlikler, ağaç kayıtları ve medya dosyaları sunucu yeniden başladığında sıfırlanabilir. "
            "Kalıcı olması için aşağıdaki ZIP yedeğini indirip GitHub deponuza (`data/` ve `media/`) yükleyebilirsiniz."
        )
        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
            if DATA_FILE.exists():
                zf.write(DATA_FILE, "data/activities.json")
            if TREES_FILE.exists():
                zf.write(TREES_FILE, "data/trees.json")
            for p in VIDEO_DIR.glob("*"):
                zf.write(p, f"media/videos/{p.name}")
            for p in IMAGE_DIR.glob("*"):
                zf.write(p, f"media/images/{p.name}")
            for p in DOCS_DIR.glob("*"):
                zf.write(p, f"media/docs/{p.name}")
        st.download_button(
            "📦 Güncel İçerik Yedeğini İndir (.zip)",
            data=zip_buf.getvalue(),
            file_name="gelecege_iz_birak_yedek.zip",
            mime="application/zip",
        )

elif selected_key == "gizlilik":
    st.subheader("🔒 Hakkında, Lig Bağlantısı ve KVKK Gizlilik Beyanı")
    st.markdown(
        """
        **Proje:** Geleceğe İz Bırak – 10/C Sağlıklı Yaşam Projesi  
        **Okul / Sınıf:** Kiraz Anadolu Lisesi • 10/C  
        **Ana Program:** [İzmir Yeşilay Sağlıklı Yaşam Ligi (2026–2027)](https://izmiryesilaysaglikliyasamligi.com/)  

        #### Gizlilik İlkelerimiz (Bölüm 11.1)
- **Hesap ve Üyelik Yok:** Ziyaretçilerden giriş, e-posta, ad-soyad veya telefon numarası istenmez.
- **İzleyici / Çerez Yok:** Reklam, analitik veya üçüncü taraf takip pikseli kullanılmaz.
- **Üçüncü Taraf Kaynak Yok:** Yazı tipleri ve görseller yerel olarak sunulur.
- **İsimsiz ve Onaylı İçerik:** Yalnızca okul onaylı ve veli izinli görseller/videolar paylaşılır.
        """
    )
