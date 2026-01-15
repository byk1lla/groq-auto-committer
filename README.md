# GROQ AI Auto-Committer

Bu proje, dosya değişikliklerini otomatik takip edip (`watchdog`), değişiklikleri `git add` ile sahneleyip (`git add .`), `git diff --cached` çıktısını bir AI modeline göndererek otomatik, kısa ve teknik commit mesajları üreten ve ardından `git commit` + `git push` yapan bir yardımcı script sağlar.

Not: Bu araç bir CI değil, yerel geliştirme yardımcısıdır. Otomatik commit/push işlemleri yapacağı için dikkatli kullanın.

## Öne Çıkan Özellikler

- Değişiklik algıladığında otomatik olarak commit mesajı üretir (Türkçe, teknik, kısa).
- `Groq` AI modelini kullanır (API anahtarı gerektirir).
- `.env` ile API anahtarını gizli tutar; `.env` Git'e gönderilmez.
- `rich` ile konsolda renkli, takip edilebilir çıktı sunar.

## Güvenlik & Gizlilik

- API anahtarınızı asla doğrudan `commiter.py` içine yazmayın.
- `.env` dosyanızı kesinlikle versiyon kontrolüne eklemeyin. Repo kökünde `.gitignore` dosyası bulunmaktadır.
- Paylaşılan repolarda hassas anahtarları saklamamak için `GITHUB_SECRETS` veya benzeri gizli yönetim sistemleri tercih edin.

## Gereksinimler

- Python 3.10+ önerilir.
- Paketler: `watchdog`, `groq`, `rich`, `python-dotenv`.

Kurulum örneği:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Ortam Değişkenleri

- `GROQ_API_KEY` (zorunlu): Groq API anahtarı.
- `MODEL` (opsiyonel): Kullanılacak model; default `llama-3.3-70b-versatile`.
- `DEBOUNCE_SECONDS` (opsiyonel): Ardışık commit tetiklemeleri arasındaki minimum saniye (default `10`).

Kullanım için örnek `.env` (bkz: `.env.example`):

```
GROQ_API_KEY=sk_your_real_key_here
MODEL=llama-3.3-70b-versatile
DEBOUNCE_SECONDS=10
```

## Çalıştırma

Basitçe:

```bash
python commiter.py
```

- Script çalıştığı dizini izler. Dosya değişiklikleri algılandığında stage -> AI commit mesajı -> commit -> push adımlarını otomatik yapar.
- Eğer `GROQ_API_KEY` bulunamazsa script başında hata verip çıkacaktır.

## Öneriler ve İyi Uygulamalar

- `DEBOUNCE_SECONDS` değerini ekip pratiklerinize göre ayarlayın (ör. 10-30s).
- Küçük ve sık yapılan değişiklikler için otomatik commit faydalıdır; büyük refactor veya WIP durumlarında devre dışı bırakmayı düşünün.
- CI / CD pipeline'larınızda otomatik push yapan agent'ların erişim yönetimine dikkat edin.

## Troubleshooting (Sorun Giderme)

- "`GROQ_API_KEY` ortam değişkeni bulunamadı": `.env` dosyasını eklediğinizden veya ortam değişkenini `export` ile ayarladığınızdan emin olun.
- `git push` başarısız olursa: uzak repo izinleri, doğrulanmış SSH/HTTPS ayarlarınızı kontrol edin.
- Paket hataları için: `pip install -r requirements.txt` ve Python versiyonunuzu kontrol edin.

## Geliştirme & Katkı

- Kod basit ve tek dosya yapısında tutuldu; katkılar için PR açabilirsiniz.
- Yeni özellik önerileri: commit mesajları için farklı diller desteği, commit toplama kuralları (ignore-matcher), dry-run modu, veya PR oluşturma yerine doğrudan push yerine branch/PR workflow.

---

Güvenli kullanım: `.env` dosyanızı paylaşmayın. Herhangi bir yardım isterseniz README veya dosyalar üzerinden yardımcı olabilirim.
