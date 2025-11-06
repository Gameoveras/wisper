# Katkı Rehberi

Teşekkürler! Bu projeye katkı vermek için aşağıdaki adımları izleyin.

## Ortam Kurulumu
- Python 3.10+ kurulu olmalı
- ffmpeg kurun (macOS): `brew install ffmpeg pkg-config`
- Sanal ortam oluşturun:
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate  # Mac/Linux
  # Windows: .venv\\Scripts\\activate
  pip install -r requirements.txt
  ```

## Çalıştırma
```bash
python app.py
```

## Geliştirme Kuralları
- Kod stili: `black` ve `flake8` (CI otomatik kontrol eder)
- PR açmadan önce lütfen kendi makinenizde kontrol edin:
  ```bash
  pip install black flake8
  black .
  flake8 . --max-line-length=100
  ```

## Katkı Süreci
1. Fork alın ve branch açın: `feat/konu-basligi` veya `fix/hata-adi`
2. Anlamlı commit mesajları yazın
3. PR oluşturun ve değişikliklerin amacını açıklayın

Teşekkürler! 🙌

