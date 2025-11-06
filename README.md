## YouTube -> Metin ve SRT (TR/EN) | Tkinter + Whisper

Bu uygulama, YouTube videolarından sesi indirir, faster-whisper (yerel, CTranslate2 tabanlı) ile transkripsiyon yapar ve SRT altyazı dosyaları üretir. İsteğe bağlı olarak İngilizce çeviri (Whisper `translate`) ve Türkçe çeviri (OpenAI Chat veya Google Translate fallback) de üretilebilir.

### Özellikler
- YouTube URL'den ses indirme (`yt_dlp`)
- Whisper ile orijinal dilde transkripsiyon ve `.srt`
- Whisper `task=translate` ile İngilizce çeviri ve `.srt`
- Türkçe çeviri için iki yöntem:
  - OpenAI Chat (varsa `OPENAI_API_KEY`)
  - Yoksa `googletrans` fallback
- Tkinter arayüz: URL girişi, çıktı klasörü seçimi, seçenekler ve ilerleme günlüğü

### Gereksinimler
- Python 3.10+ (3.13 dahil)
- ffmpeg (Mac): `brew install ffmpeg`
- (Önerilir) Sanal ortam: `python -m venv .venv && source .venv/bin/activate`

### Kurulum
```bash
# Sanal ortam (önerilir)
python3 -m venv .venv
source .venv/bin/activate  # Mac/Linux
# Windows: .venv\Scripts\activate

# Sistem bağımlılıkları (Mac)
brew install ffmpeg pkg-config

# Python paketleri
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

Not: 
- Model ilk çalıştırmada ağırlıkları indirir (ör: `base`, `small`, `medium`, `large`). CPU ile çalışır; CTranslate2 `compute_type=int8` ile optimize edilmiştir.
- `av` derleme sorunu nedeniyle bu repo `ctranslate2` + `soundfile` kullanır.

### OpenAI Anahtarı (isteğe bağlı)
Türkçe çeviri için OpenAI Chat kullanılacaksa:
```bash
export OPENAI_API_KEY=YOUR_KEY
```

Anahtar yoksa uygulama `googletrans` ile çeviri dener.

### Çalıştırma
```bash
python app.py
```

Arayüzden:
- YouTube URL'sini girin
- Çıktı klasörünü seçin
- Üretmek istediğiniz dosyaları işaretleyin (Orijinal SRT, İngilizce SRT, Türkçe SRT)
- Model boyutunu seçin ve Başlat'a tıklayın

### Çıktılar
- İndirilen ses dosyası: `<video_title>.wav`
- Orijinal transkripsiyon: `<video_title>.srt`
- İngilizce çeviri: `<video_title>.en.srt`
- Türkçe çeviri: `<video_title>.tr.srt`

### Sorun Giderme
- `ffmpeg` bulunamadı: `brew install ffmpeg` (Mac)
- Derleme hatası alırsanız Python 3.13 ile faster-whisper uyumludur; eski `openai-whisper` yerine bu repo kullanılmaktadır.
- Çeviri yavaş: Uzun videolarda işlem süreleri uzar. Daha küçük `model size` seçmeyi deneyin (örn. `base` veya `small`).


