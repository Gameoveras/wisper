import os
import json
import time
from typing import Dict, List, Optional, Tuple, Callable

import yt_dlp


def download_audio_from_youtube(youtube_url: str, output_dir: str, progress_cb: Optional[Callable[[str], None]] = None) -> Tuple[str, str]:
    os.makedirs(output_dir, exist_ok=True)

    def _log(msg: str) -> None:
        if progress_cb:
            progress_cb(msg)

    # Basit ve güvenli dosya adı oluştur (timestamp bazlı)
    timestamp = int(time.time())
    safe_filename = f"video_{timestamp}"
    
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(output_dir, f"{safe_filename}.%(ext)s"),
        "noprogress": True,
        "quiet": True,
        "no_warnings": True,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192",
            }
        ],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(youtube_url, download=True)
        title = info.get("title") or "audio"
        
        # İndirilen dosyayı bul
        downloaded_file = None
        for ext in ("wav", "m4a", "mp3", "webm", "flac"):
            cand = os.path.join(output_dir, f"{safe_filename}.{ext}")
            if os.path.exists(cand):
                downloaded_file = cand
                break
        
        # Dosya bulunamadıysa hata ver
        if not downloaded_file:
            raise FileNotFoundError(f"İndirilen ses dosyası bulunamadı: {safe_filename}.*")
        
        wav_path = downloaded_file

    _log(f"Ses indirildi: {os.path.basename(wav_path)} (Başlık: {title})")
    return wav_path, title


def whisper_transcribe(audio_path: str, model_size: str = "base", task: str = "transcribe", language: Optional[str] = None, progress_cb: Optional[Callable[[str], None]] = None) -> Dict:
    from faster_whisper import WhisperModel

    def _log(msg: str) -> None:
        if progress_cb:
            progress_cb(msg)

    _log(f"Whisper modeli yukleniyor: {model_size}")
    
    # faster-whisper kullan
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    
    _log("Transkripsiyon basladi...")
    started = time.time()
    
    # faster-whisper API'si
    segments_iter, info = model.transcribe(
        audio_path, 
        task=task,
        language=language,
        beam_size=5,
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=500)
    )
    
    segments_list = []
    for seg in segments_iter:
        segments_list.append({
            "start": float(seg.start),
            "end": float(seg.end),
            "text": seg.text.strip(),
        })
    
    dur = time.time() - started
    _log(f"Transkripsiyon tamamlandi ({dur:.1f}s, Dil: {info.language})")
    return {"segments": segments_list}


def translate_segments_to_turkish(segments: List[Dict], progress_cb: Optional[Callable[[str], None]] = None, api_key: Optional[str] = None) -> List[Dict]:
    def _log(msg: str) -> None:
        if progress_cb:
            progress_cb(msg)

    # Try OpenAI first, fallback to googletrans
    api_key = api_key or os.environ.get("OPENAI_API_KEY")
    texts = [seg.get("text", "") for seg in segments]

    if api_key:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=api_key)
            # Translate in chunks to avoid overly long prompts
            translated: List[str] = []
            chunk_size = 40
            for i in range(0, len(texts), chunk_size):
                chunk = texts[i : i + chunk_size]
                payload = json.dumps({"items": chunk}, ensure_ascii=False)
                messages = [
                    {"role": "system", "content": "You are a professional translator to Turkish. Return only JSON."},
                    {
                        "role": "user",
                        "content": (
                            "Translate each array item to Turkish, return JSON with key 'items'.\n"
                            "Keep same order. Input JSON follows:\n" + payload
                        ),
                    },
                ]
                resp = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=messages,
                    temperature=0.0,
                )
                content = resp.choices[0].message.content or "{}"
                data = json.loads(content)
                translated.extend(list(data.get("items", [])))
            out: List[Dict] = []
            for s, t in zip(segments, translated):
                new_seg = dict(s)
                new_seg["text"] = (t or "").strip()
                out.append(new_seg)
            _log("Turkce ceviri: OpenAI kullanildi.")
            return out
        except Exception:
            _log("OpenAI ile ceviri basarisiz. googletrans'a donuyor...")

    try:
        # Fallback: deep-translator (Google Translate)
        from deep_translator import GoogleTranslator  # type: ignore

        translator = GoogleTranslator(source="auto", target="tr")
        out: List[Dict] = []
        for s in segments:
            txt = s.get("text", "")
            tr_txt = translator.translate(txt) if txt else ""
            new_seg = dict(s)
            new_seg["text"] = (tr_txt or "").strip()
            out.append(new_seg)
        _log("Turkce ceviri: deep-translator kullanildi.")
        return out
    except Exception as e:
        _log(f"Turkce ceviri basarisiz: {e}")
        return segments


