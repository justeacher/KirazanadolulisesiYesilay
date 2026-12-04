# Geleceğe İz Bırak — Kiraz Anadolu Lisesi 10/C (Streamlit + QR Portfolyo)

İzmir Yeşilay Sağlıklı Yaşam Ligi (2026–2027) kapsamında Kiraz Anadolu Lisesi 10/C sınıfı için hazırlanan **KVKK dostu dijital portfolyo, haftalık video/fotoğraf galerisi ve statik QR kod merkezi**.

## İçerik
- `app.py`: Ana Streamlit uygulaması (6 Tema İz Haritası, Etki Paneli, Dere Kenarı Yeşil Koridor, QR Kod Merkezi, Öğretmen Haftalık Ekleme Paneli)
- `data/activities.json`: İlk 2 etkinlik videosuyla hazır etkinlik veritabanı
- `media/videos/`:
  - `tema1_iyilik_zinciri.mp4` (Tema 1 – İyilik Zinciri)
  - `tema2_hareket_sunum.mp4` (Tema 2 – Hareket Festivali, Harita, Ders Arası 5 Dakika)
- `assets/logo.png`: 10/C Proje Logosu
- `.streamlit/config.toml`: Yeşilay / Kiraz Anadolu Lisesi renk teması

## GitHub ve Streamlit Community Cloud ile Yayınlama (Ücretsiz)
1. **GitHub'a Yükleyin (`https://github.com/justeacher/`):**
   - GitHub'da yeni bir depo oluşturun (ör. `gelecege-iz-birak-10c`).
   - Bu klasörün içindeki tüm dosya ve alt klasörleri depoya yükleyin (`git push` önerilir; çünkü web arayüzünde tek dosya sınırı 25 MB'dır, videolarınız 16 MB ve 20 MB olduğu için sınırın altındadır ancak klasör yapısını korumak için `git` veya sürükle-bırak kullanabilirsiniz).
2. **Streamlit Community Cloud'a Bağlayın:**
   - [share.streamlit.io](https://share.streamlit.io) adresine GitHub hesabınızla giriş yapın.
   - **New app** → Deponuzu (`justeacher/gelecege-iz-birak-10c`) ve `app.py` dosyasını seçip **Deploy** butonuna tıklayın.
   - Uygulama yayınlandığında size `https://....streamlit.app` şeklinde kalıcı bir adres verilir.
3. **QR Kodları Yazdırın:**
   - Uygulamadaki **📱 QR Kod Merkezi** sekmesine gidin, yayınlanan adresinizi yazın ve her tema/pano için statik QR kodları PNG olarak indirip okul panolarına asın.

## Haftalık Video ve Resim Ekleme
- **Yöntem 1 (Hızlı – Uygulama İçinden):** **👩‍🏫 Öğretmen Haftalık Ekleme** sekmesine girin (varsayılan PIN: `102026`), haftayı/temayı seçip video veya fotoğrafları yükleyin. Kalıcı saklama için aynı sekmedeki **Güncel İçerik Yedeğini İndir (.zip)** butonuyla yedeği alıp GitHub deponuza aktarabilirsiniz.
- **Yöntem 2 (Kalıcı – GitHub Üzerinden):** Yeni video/resimleri doğrudan GitHub deponuzdaki `media/videos/` veya `media/images/` klasörüne yükleyip `data/activities.json` dosyasına ekleyin; Streamlit sayfanız birkaç saniye içinde otomatik güncellenir.
