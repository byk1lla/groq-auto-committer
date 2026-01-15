<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Groq-AI_Powered-orange?style=for-the-badge&logo=ai&logoColor=white" alt="Groq AI">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Version-3.0-purple?style=for-the-badge" alt="Version">
</p>

<h1 align="center">🤖 GROQ AI Auto-Committer</h1>

<p align="center">
  <b>Kod yazın, AI otomatik commit atsın!</b><br>
  <sub>Dosya değişikliklerini izleyen, AI ile commit mesajı üreten ve otomatik push yapan geliştirici aracı.</sub>
</p>

---

## ✨ Özellikler

| Özellik | Açıklama |
|---------|----------|
| 🤖 **AI Commit Mesajları** | Groq AI ile profesyonel, teknik commit mesajları |
| 🌐 **Çoklu Dil** | Türkçe 🇹🇷 ve İngilizce 🇬🇧 commit mesajı desteği |
| 🔒 **Branch Koruması** | main/master gibi branch'larda otomatik commit engelleme |
| 👀 **Gerçek Zamanlı İzleme** | Watchdog ile anlık dosya değişiklik algılama |
| ✅ **Onay Mekanizması** | İsteğe bağlı commit öncesi onay isteme |
| 🔍 **Dry-Run Modu** | Gerçek commit yapmadan önizleme |
| 📊 **İstatistikler** | Günlük, haftalık ve toplam commit takibi |
| ⚙️ **Kurulum Sihirbazı** | İlk çalıştırmada interaktif kurulum |
| 🎨 **Renkli Arayüz** | Rich kütüphanesi ile güzel terminal çıktıları |

---

## 🚀 Hızlı Başlangıç

### 1. Gereksinimleri Yükleyin

```bash
# Virtual environment oluşturun (önerilen)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Paketleri yükleyin
pip install -r requirements.txt
```

### 2. Programı Başlatın

```bash
python commiter.py
```

İlk çalıştırmada **kurulum sihirbazı** otomatik açılacak:

```
╔═══════════════════════════════════════════════════╗
║        ✨ İlk Kurulum Sihirbazı                   ║
╚═══════════════════════════════════════════════════╝

📌 ADIM 1/6: GROQ API Anahtarı
📌 ADIM 2/6: Commit Mesajı Dili
📌 ADIM 3/6: AI Model Seçimi
📌 ADIM 4/6: Bekleme Süresi
📌 ADIM 5/6: Branch Koruması
📌 ADIM 6/6: Commit Onayı
```

---

## ⚙️ Yapılandırma

Tüm ayarlar `.env` dosyasında saklanır. İlk kurulumda otomatik oluşturulur veya `.env.example` dosyasını kopyalayabilirsiniz:

```bash
cp .env.example .env
```

### Ortam Değişkenleri

| Değişken | Açıklama | Varsayılan |
|----------|----------|------------|
| `GROQ_API_KEY` | Groq API anahtarı **(zorunlu)** | - |
| `MODEL` | AI modeli | `llama-3.3-70b-versatile` |
| `COMMIT_LANGUAGE` | Commit dili (`tr` / `en`) | `tr` |
| `DEBOUNCE_SECONDS` | Commit arası bekleme (saniye) | `10` |
| `REQUIRE_CONFIRMATION` | Commit öncesi onay | `false` |
| `DRY_RUN` | Önizleme modu | `false` |
| `PROTECTED_BRANCHES` | Korunan branch'ler (virgülle) | `main,master` |
| `CUSTOM_IGNORE` | Özel hariç tutulanlar (virgülle) | - |

### Örnek `.env` Dosyası

```env
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxx
MODEL=llama-3.3-70b-versatile
COMMIT_LANGUAGE=tr
DEBOUNCE_SECONDS=10
REQUIRE_CONFIRMATION=false
DRY_RUN=false
PROTECTED_BRANCHES=main,master
CUSTOM_IGNORE=*.log,temp/
```

---

## 🎮 Kullanım

### Temel Komutlar

```bash
# Normal başlatma
python commiter.py

# Kurulumu yeniden yap
python commiter.py --setup

# Ayarlar menüsünü aç
python commiter.py --settings
```

### Çalışma Akışı

```
1. 📂 Dosya değişikliği algılanır
2. 📦 Değişiklikler stage'lenir (git add .)
3. 🤖 AI commit mesajı üretir
4. ✅ (Opsiyonel) Kullanıcı onayı beklenir
5. 💾 Commit atılır
6. 🚀 GitHub'a push yapılır
7. 📊 İstatistikler güncellenir
```

---

## 🛡️ Güvenlik

### Branch Koruması

Belirtilen branch'larda otomatik commit engellenir:

```env
PROTECTED_BRANCHES=main,master,production
```

Bu sayede yanlışlıkla production branch'a commit atılması önlenir.

### API Anahtarı Güvenliği

- ⚠️ API anahtarınızı asla kod içinde paylaşmayın
- ✅ `.env` dosyası `.gitignore`'a eklidir
- ✅ Sadece `.env.example` paylaşılır (anahtar içermez)

---

## 📊 İstatistikler

Program kapanırken veya `--settings` menüsünden istatistiklerinizi görebilirsiniz:

```
╭──────────── 📊 Commit İstatistikleri ────────────╮
│ 🔢 Toplam Commit │       142        │
│ 📅 Bugün         │        12        │
│ 📆 Bu Hafta      │        47        │
╰──────────────────────────────────────────────────╯
```

---

## 🔧 Mevcut AI Modelleri

| Model | Özellik |
|-------|---------|
| `llama-3.3-70b-versatile` | En gelişmiş, detaylı mesajlar **(Önerilen)** |
| `llama-3.1-8b-instant` | Hızlı, basit projeler için |
| `mixtral-8x7b-32768` | Uzun diff'ler için ideal |
| `gemma2-9b-it` | Hafif ve hızlı |

---

## 🐛 Sorun Giderme

### API Anahtarı Hatası

```
❌ GROQ_API_KEY bulunamadı!
```

**Çözüm:** `.env` dosyanızı kontrol edin veya `python commiter.py --setup` ile yeniden kurulum yapın.

### Push Hatası

```
❌ Push başarısız
```

**Çözüm:**
- Git remote ayarlarını kontrol edin: `git remote -v`
- SSH anahtarınızı kontrol edin
- GitHub token'ınızın geçerli olduğundan emin olun

### Branch Koruması Uyarısı

```
🔒 KORUNMUŞ BRANCH! Branch 'main' korumalıdır.
```

**Çözüm:** Başka bir branch'a geçin veya `.env`'de `PROTECTED_BRANCHES` ayarını değiştirin.

---

## 📦 Gereksinimler

```
watchdog>=3.0.0
groq>=0.4.0
rich>=13.0.0
python-dotenv>=1.0.0
```

---

## 🤝 Katkıda Bulunma

1. Fork'layın
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Değişikliklerinizi commit'leyin
4. Branch'inizi push'layın (`git push origin feature/amazing-feature`)
5. Pull Request açın

---

## 📄 Lisans

MIT License - Detaylar için [LICENSE](LICENSE) dosyasına bakın.

---

<p align="center">
  <sub>Made with ❤️ by developers, for developers.</sub>
</p>
