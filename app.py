import io
import json
import os
import re
import uuid
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd
import qrcode
import streamlit as st

st.set_page_config(
    page_title="Geleceğe İz Bırak • Kiraz Anadolu Lisesi 10/C",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "data" / "activities.json"
TREES_FILE = ROOT / "data" / "trees.json"
VIDEO_DIR = ROOT / "media" / "videos"
IMAGE_DIR = ROOT / "media" / "images"
LOGO_PATH = ROOT / "assets" / "logo.png"

VIDEO_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)
(ROOT / "data").mkdir(parents=True, exist_ok=True)

THEMES = [
    {
        "id": "tema1",
        "ad": "Tema 1 – Sorumluluk ve İyilik Hâli",
        "iz": "İyilik İzi",
        "simge": "🔗",
        "donem": "23–27 Kasım 2026",
        "ozet": "İyilik Zinciri, Teşekkür Kutusu ve Sağlıklı Yaşam Dedektifleri ile okul içi dayanışma.",
    },
    {
        "id": "tema2",
        "ad": "Tema 2 – Sağlıklı Yaşamda Hareket",
        "iz": "Adım İzi",
        "simge": "👣",
        "donem": "30 Kasım – 11 Aralık 2026",
        "ozet": "10/C Hareket Festivali, Okul Hareket Haritası ve Ders Arası 5 Dakika akran liderliği.",
    },
    {
        "id": "tema3",
        "ad": "Tema 3 – YeşilFest",
        "iz": "Paylaşım İzi",
        "simge": "🚩",
        "donem": "14–31 Aralık 2026",
        "ozet": "Bilgi yarışması, Karar Labirenti, akran eğitimi stantları ve QR İz Avı.",
    },
    {
        "id": "tema4",
        "ad": "Tema 4 – Geleceğe İz Bırak",
        "iz": "Yeşil İz",
        "simge": "🌿",
        "donem": "11 Kasım 2026 – Mayıs 2027",
        "ozet": "Dere Kenarı Yeşil Koridor fidan dikimi, Tohumdan Yarınlara köşesi, 2036 Zaman Kapsülü ve Miras Devri.",
    },
    {
        "id": "tema5",
        "ad": "Tema 5 – Sağlıklı Yaşamda Sanat",
        "iz": "Renk İzi",
        "simge": "🎨",
        "donem": "8–19 Şubat 2027",
        "ozet": "QR kodlu Konuşan Sergi ve Bir Mesaj, Bir Sahne Forum Tiyatrosu.",
    },
    {
        "id": "tema6",
        "ad": "Tema 6 – Dijital Denge",
        "iz": "Denge İzi",
        "simge": "⚖️",
        "donem": "22–26 Şubat 2027",
        "ozet": "Çevrimdışı Kulüp, Telefonsuz Masa Köşeleri ve Dijital Denge Sözleşmesi.",
    },
]
THEME_MAP = {t["id"]: t for t in THEMES}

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
        return str(st.secrets.get("TEACHER_PIN", "102026"))
    except Exception:
        return "102026"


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
    img = qr.make_image(fill_color="#1B2A20", back_color="#FFFFFF")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def render_activity_card(act: dict):
    with st.container(border=True):
        st.markdown(f"**{act.get('hafta', '')}** · `{act.get('iz_adi', '')}`")
        st.subheader(act.get("baslik", "Etkinlik"))
        if act.get("aciklama"):
            st.write(act["aciklama"])

        videos = act.get("videolar", [])
        images = act.get("resimler", [])

        if videos:
            for v_rel in videos:
                v_path = ROOT / v_rel
                if v_path.exists():
                    _, v_mid, _ = st.columns([1, 3, 1])
                    with v_mid:
                        st.video(str(v_path))
                else:
                    st.info(f"Video dosyası henüz depoya yüklenmemiş: `{v_rel}`")

        if images:
            cols = st.columns(min(3, len(images)))
            for idx, img_rel in enumerate(images):
                img_path = ROOT / img_rel
                with cols[idx % len(cols)]:
                    if img_path.exists():
                        st.image(str(img_path), use_container_width=True)
                    else:
                        st.info(f"Görsel bulunamadı: `{img_rel}`")


# --- CSS (local only, zero external CDN) ---
st.markdown(
    """
    <style>
    /* Zorunlu acik tema ve yuksek kontrast (karanlik mod bozulmalarini onler) */
    .stApp {
        background-color: #F6FAF6 !important;
        color: #16241B !important;
    }
    [data-testid="stHeader"] {
        background-color: rgba(246, 250, 246, 0.92) !important;
    }
    [data-testid="stSidebar"] {
        background-color: #E9F2EA !important;
        color: #16241B !important;
    }
    [data-testid="stSidebar"] * {
        color: #16241B !important;
    }
    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp li, .stApp label, .stApp span {
        color: #16241B;
    }
    [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
        color: #143D23 !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        border-color: #CFE0D2 !important;
        border-radius: 10px !important;
    }
    .kvkk-banner {
        background-color: #E2F0E5 !important;
        color: #143620 !important;
        border-left: 4px solid #1B6B3A;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        font-size: 0.94rem;
        margin-bottom: 1rem;
    }
    .kvkk-banner strong {
        color: #143620 !important;
    }
    .slogan-box {
        font-style: italic;
        color: #1B6B3A !important;
        font-weight: 600;
        font-size: 1.05rem;
    }
    /* Buton kontrastlari */
    button[kind="primary"] {
        background-color: #1B6B3A !important;
        color: #FFFFFF !important;
        border: none !important;
    }
    button[kind="primary"] * {
        color: #FFFFFF !important;
    }
    button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: #1B6B3A !important;
        border: 1px solid #1B6B3A !important;
    }
    /* Dikey ve yatay videolari ekrana gore olcekle */
    div[data-testid="stVideo"] {
        max-width: 100% !important;
        margin: 0.5rem auto !important;
    }
    div[data-testid="stVideo"] video {
        max-height: 440px !important;
        width: 100% !important;
        object-fit: contain !important;
        border-radius: 10px !important;
        background-color: #101A14 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Query param navigation for static QR codes ---
qp_page = st.query_params.get("sayfa", "ana")
if qp_page not in PAGES:
    qp_page = "ana"

with st.sidebar:
    if LOGO_PATH.exists():
        st.image(str(LOGO_PATH), width=160)
    st.markdown("### Geleceğe İz Bırak")
    st.caption("Kiraz Anadolu Lisesi • 10/C | İzmir Yeşilay Sağlıklı Yaşam Ligi (2026–2027)")

    page_keys = list(PAGES.keys())
    selected_key = st.radio(
        "Bölümler",
        options=page_keys,
        index=page_keys.index(qp_page),
        format_func=lambda k: PAGES[k],
    )
    if selected_key != qp_page:
        st.query_params["sayfa"] = selected_key

    st.divider()
    st.caption("🔒 Bu sitede kişisel veri, çerez veya konum takibi toplanmaz.")

activities = load_json(DATA_FILE, [])
trees = load_json(TREES_FILE, [])

# --- Header ---
h_col1, h_col2 = st.columns([1, 5], vertical_alignment="center")
with h_col1:
    if LOGO_PATH.exists():
        st.image(str(LOGO_PATH), width=110)
with h_col2:
    st.title("GELECEĞE İZ BIRAK — 10/C")
    st.markdown(
        '<div class="slogan-box">“Sağlıklı birey, güçlü gelecek, bilinçli toplum.”</div>',
        unsafe_allow_html=True,
    )
    st.caption("Kiraz Anadolu Lisesi • İzmir Yeşilay Sağlıklı Yaşam Ligi • 2026–2027")

st.markdown(
    '<div class="kvkk-banner">🔒 <strong>KVKK Dostu Dijital Portfolyo:</strong> Bu sayfada öğrenci adı, kimlik bilgisi, çerez veya ziyaretçi takibi bulunmaz. Tüm içerikler okul onaylıdır.</div>',
    unsafe_allow_html=True,
)

# --- Page Routing ---
if selected_key == "ana":
    st.subheader("🗺️ İz Haritası & Etki Paneli")
    total_acts = len(activities)
    total_videos = sum(len(a.get("videolar", [])) for a in activities)
    total_imgs = sum(len(a.get("resimler", [])) for a in activities)
    alive_trees = sum(1 for t in trees if t.get("durum") == "Canlı")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Yayınlanan Etkinlik", total_acts)
    k2.metric("Etkinlik Videosu", total_videos)
    k3.metric("Etkinlik Fotoğrafı", total_imgs)
    k4.metric("Dere Kenarı Canlı Fidan", f"{alive_trees} / {len(trees)}")

    st.markdown("#### Altı Tema Yolculuğu")
    t_cols = st.columns(3)
    for idx, t in enumerate(THEMES):
        count = sum(1 for a in activities if a.get("tema_id") == t["id"])
        with t_cols[idx % 3]:
            with st.container(border=True):
                st.markdown(f"### {t['simge']} {t['iz']}")
                st.markdown(f"**{t['ad']}**")
                st.caption(f"📅 {t['donem']}")
                st.write(t["ozet"])
                st.caption(f"📁 Eklenen içerik: **{count}**")

    st.divider()
    st.subheader("🎬 Son Eklenen Haftalık Etkinlikler")
    if not activities:
        st.info("Henüz etkinlik eklenmedi. Öğretmen panelinden ilk içeriği ekleyebilirsiniz.")
    else:
        for act in reversed(activities):
            render_activity_card(act)

elif selected_key in THEME_MAP:
    t = THEME_MAP[selected_key]
    st.subheader(f"{t['simge']} {t['ad']} ({t['iz']})")
    st.caption(f"Önerilen Uygulama Dönemi: {t['donem']}")
    st.write(t["ozet"])
    st.divider()

    filtered = [a for a in activities if a.get("tema_id") == selected_key]
    if not filtered:
        st.info(
            "Bu tema için henüz video veya fotoğraf eklenmedi. "
            "Etkinlik tamamlandığında **Öğretmen Haftalık Ekleme** sekmesinden yükleyebilirsiniz."
        )
    else:
        for act in reversed(filtered):
            render_activity_card(act)

elif selected_key == "agac":
    st.subheader("🌳 Dere Kenarı Yeşil Koridor — Ağaç Takip Çizelgesi")
    st.write(
        "Kiraz ilçesinde yerli türlerle oluşturulan **10/C Yeşil Koridoru** fidanları isimsiz numaralarla takip edilir. "
        "Her fidan için tek cümlelik bir sağlıklı yaşam sözü kaydedilir."
    )
    if trees:
        df = pd.DataFrame(trees)
        df.columns = ["Ağaç No", "Tür", "Dikim Tarihi", "Durum", "Sağlıklı Yaşam Sözü"]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("Henüz ağaç kaydı bulunmuyor.")

elif selected_key == "qr":
    st.subheader("📱 Statik QR Kod Merkezi (Bölüm 17)")
    st.write(
        "Uygulamanızı **Streamlit Community Cloud** veya okul sunucusunda yayınladıktan sonra "
        "aşağıya site adresinizi yazın. Her pano ve tema için statik, reklamsız ve takipçisiz QR kodları PNG olarak indirebilirsiniz."
    )
    base_url = st.text_input(
        "Yayınlanan Site Adresi (URL)",
        value="https://gelecege-iz-birak-10c.streamlit.app",
        help="Örn: https://kullaniciadi-proje.streamlit.app",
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
    st.subheader("👩‍🏫 Öğretmen Haftalık Video & Resim Ekleme Paneli")
    st.write(
        "Haftalık etkinlik videolarını (`.mp4`) ve fotoğraflarını (`.jpg`, `.png`) buradan ekleyebilirsiniz. "
        "KVKK gereği öğrenci tam adları veya izinsiz yüz görüntüleri yüklemeyiniz."
    )

    pin_input = st.text_input("Öğretmen Erişim Kodu (Varsayılan: 102026)", type="password")
    if pin_input != get_teacher_pin():
        if pin_input:
            st.error("Hatalı erişim kodu.")
        st.info("Devam etmek için öğretmen erişim kodunu girin (`.streamlit/secrets.toml` içinden `TEACHER_PIN` ile değiştirilebilir).")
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
            submitted = st.form_submit_button("Etkinliği Yayınla", type="primary")

        if submitted:
            if not baslik_str.strip():
                st.error("Lütfen bir etkinlik başlığı girin.")
            elif not up_videos and not up_images:
                st.error("Lütfen en az bir video veya fotoğraf dosyası seçin.")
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
                    "tarih": date.today().isoformat(),
                }
                activities.append(new_entry)
                save_json(DATA_FILE, activities)
                st.success(f"'{baslik_str}' başarıyla eklendi!")
                st.rerun()

        st.divider()
        st.markdown("#### 💾 Kalıcı Yedekleme (GitHub Senkronizasyonu)")
        st.caption(
            "Streamlit Cloud üzerinde eklediğiniz dosyalar sunucu yeniden başladığında sıfırlanabilir. "
            "Kalıcı olması için aşağıdaki ZIP yedeğini indirip GitHub deponuza (`data/` ve `media/`) yükleyebilirsiniz."
        )
        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
            if DATA_FILE.exists():
                zf.write(DATA_FILE, "data/activities.json")
            for p in VIDEO_DIR.glob("*"):
                zf.write(p, f"media/videos/{p.name}")
            for p in IMAGE_DIR.glob("*"):
                zf.write(p, f"media/images/{p.name}")
        st.download_button(
            "📦 Güncel İçerik Yedeğini İndir (.zip)",
            data=zip_buf.getvalue(),
            file_name="gelecege_iz_birak_yedek.zip",
            mime="application/zip",
        )

elif selected_key == "gizlilik":
    st.subheader("🔒 Hakkında ve KVKK Gizlilik Beyanı")
    st.markdown(
        """
        **Proje:** Geleceğe İz Bırak – 10/C Sağlıklı Yaşam Projesi  
        **Okul / Sınıf:** Kiraz Anadolu Lisesi • 10/C  
        **Kapsam:** İzmir Yeşilay Sağlıklı Yaşam Ligi (2026–2027)  

        #### Gizlilik İlkelerimiz (Bölüm 11.1)
        - **Hesap ve Üyelik Yok:** Ziyaretçilerden giriş, e-posta, ad-soyad veya telefon numarası istenmez.
        - **İzleyici / Çerez Yok:** Reklam, analitik veya üçüncü taraf takip pikseli kullanılmaz.
        - **Üçüncü Taraf Kaynak Yok:** Yazı tipleri ve görseller yerel olarak sunulur.
        - **İsimsiz ve Onaylı İçerik:** Yalnızca okul onaylı ve veli izinli görseller/videolar paylaşılır.
        """
    )
