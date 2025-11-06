import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from pipeline import download_audio_from_youtube, whisper_transcribe, translate_segments_to_turkish
from srt_utils import segments_to_srt


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("YouTube -> Metin & SRT (TR/EN) | Whisper")
        self.geometry("820x560")

        self.youtube_url_var = tk.StringVar()
        self.output_dir_var = tk.StringVar(value=os.path.abspath("outputs"))
        self.keep_original_srt_var = tk.BooleanVar(value=True)
        self.make_en_srt_var = tk.BooleanVar(value=True)
        self.make_tr_srt_var = tk.BooleanVar(value=False)
        self.model_size_var = tk.StringVar(value="base")
        self.api_key_var = tk.StringVar()

        self._build_ui()

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=12)
        root.pack(fill=tk.BOTH, expand=True)

        # URL
        url_row = ttk.Frame(root)
        url_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(url_row, text="YouTube URL:").pack(side=tk.LEFT)
        url_entry = ttk.Entry(url_row, textvariable=self.youtube_url_var)
        url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 8))

        # Output dir
        out_row = ttk.Frame(root)
        out_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(out_row, text="Çıktı Klasörü:").pack(side=tk.LEFT)
        out_entry = ttk.Entry(out_row, textvariable=self.output_dir_var)
        out_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 8))
        ttk.Button(out_row, text="Seç", command=self._choose_dir).pack(side=tk.LEFT)

        # Options
        opt_row = ttk.LabelFrame(root, text="Seçenekler")
        opt_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Checkbutton(opt_row, text="Orijinal SRT", variable=self.keep_original_srt_var).pack(side=tk.LEFT, padx=(8, 8))
        ttk.Checkbutton(opt_row, text="İngilizce SRT (Whisper translate)", variable=self.make_en_srt_var).pack(side=tk.LEFT, padx=(8, 8))
        ttk.Checkbutton(opt_row, text="Türkçe SRT (OpenAI/Google)", variable=self.make_tr_srt_var).pack(side=tk.LEFT, padx=(8, 8))

        # Model size
        model_row = ttk.Frame(root)
        model_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(model_row, text="Whisper Model:").pack(side=tk.LEFT)
        model_combo = ttk.Combobox(model_row, textvariable=self.model_size_var, values=["tiny", "base", "small", "medium", "large"], state="readonly")
        model_combo.pack(side=tk.LEFT, padx=(8, 8))

        # API Key (optional)
        api_row = ttk.Frame(root)
        api_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(api_row, text="OpenAI API Key (opsiyonel):").pack(side=tk.LEFT)
        api_entry = ttk.Entry(api_row, textvariable=self.api_key_var, show="*")
        api_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 8))

        # Start button
        btn_row = ttk.Frame(root)
        btn_row.pack(fill=tk.X)
        self.start_btn = ttk.Button(btn_row, text="Başlat", command=self._on_start)
        self.start_btn.pack(side=tk.LEFT)

        # Log
        log_frame = ttk.LabelFrame(root, text="Günlük")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(12, 0))
        self.log_text = tk.Text(log_frame, height=16)
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def _choose_dir(self) -> None:
        chosen = filedialog.askdirectory(initialdir=self.output_dir_var.get() or os.getcwd())
        if chosen:
            self.output_dir_var.set(chosen)

    def _log(self, msg: str) -> None:
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)
        self.update_idletasks()

    def _on_start(self) -> None:
        url = self.youtube_url_var.get().strip()
        out_dir = self.output_dir_var.get().strip()
        if not url:
            messagebox.showerror("Hata", "Lütfen bir YouTube URL girin.")
            return
        if not out_dir:
            messagebox.showerror("Hata", "Lütfen bir çıktı klasörü seçin.")
            return

        self.start_btn.configure(state=tk.DISABLED)
        self._log("Başlatıldı…")
        t = threading.Thread(target=self._run_pipeline, daemon=True)
        t.start()

    def _run_pipeline(self) -> None:
        try:
            audio_path, title = download_audio_from_youtube(self.youtube_url_var.get().strip(), self.output_dir_var.get().strip(), progress_cb=self._log)

            # 1) Orijinal transkripsiyon
            result = whisper_transcribe(audio_path, model_size=self.model_size_var.get(), task="transcribe", language=None, progress_cb=self._log)
            segments = result.get("segments", [])
            if self.keep_original_srt_var.get():
                srt_text = segments_to_srt(segments)
                srt_path = os.path.join(self.output_dir_var.get().strip(), f"{title}.srt")
                with open(srt_path, "w", encoding="utf-8") as f:
                    f.write(srt_text)
                self._log(f"Kaydedildi: {os.path.basename(srt_path)}")

            # 2) İngilizce çeviri (Whisper translate)
            if self.make_en_srt_var.get():
                result_en = whisper_transcribe(audio_path, model_size=self.model_size_var.get(), task="translate", language="en", progress_cb=self._log)
                segments_en = result_en.get("segments", [])
                srt_en = segments_to_srt(segments_en)
                srt_en_path = os.path.join(self.output_dir_var.get().strip(), f"{title}.en.srt")
                with open(srt_en_path, "w", encoding="utf-8") as f:
                    f.write(srt_en)
                self._log(f"Kaydedildi: {os.path.basename(srt_en_path)}")

            # 3) Türkçe çeviri (OpenAI/Google fallback)
            if self.make_tr_srt_var.get():
                tr_segments = translate_segments_to_turkish(
                    segments,
                    progress_cb=self._log,
                    api_key=(self.api_key_var.get().strip() or None),
                )
                srt_tr = segments_to_srt(tr_segments)
                srt_tr_path = os.path.join(self.output_dir_var.get().strip(), f"{title}.tr.srt")
                with open(srt_tr_path, "w", encoding="utf-8") as f:
                    f.write(srt_tr)
                self._log(f"Kaydedildi: {os.path.basename(srt_tr_path)}")

            self._log("Tümü tamamlandı.")
        except Exception as e:
            messagebox.showerror("Hata", str(e))
            self._log(f"Hata: {e}")
        finally:
            self.start_btn.configure(state=tk.NORMAL)


if __name__ == "__main__":
    app = App()
    app.mainloop()


