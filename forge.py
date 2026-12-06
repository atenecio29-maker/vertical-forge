import argparse
import os
from pathlib import Path
from PIL import Image
import numpy as np
from moviepy import (
    ImageClip,
    AudioFileClip,
    TextClip,
    CompositeVideoClip,
    concatenate_videoclips,
    afx,
)
import whisper

TARGET_W, TARGET_H = 1080, 1920


def fit_image_9_16(image_path: str) -> np.ndarray:
    """Redimensiona y recorta la imagen al centro para llenar 1080x1920 sin deformarla."""
    img = Image.open(image_path).convert("RGB")
    src_w, src_h = img.size
    target_ratio = TARGET_W / TARGET_H
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        new_h = TARGET_H
        new_w = int(src_w * (TARGET_H / src_h))
    else:
        new_w = TARGET_W
        new_h = int(src_h * (TARGET_W / src_w))

    img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - TARGET_W) // 2
    top = (new_h - TARGET_H) // 2
    img = img.crop((left, top, left + TARGET_W, top + TARGET_H))
    return np.array(img)


def generate_subtitles(audio_path: str, language: str = "es", model_size: str = "base"):
    """Transcribe el audio y devuelve segmentos con marcas de tiempo usando OpenAI Whisper."""
    print(f"[*] Cargando modelo Whisper ({model_size}) y transcribiendo audio...")
    model = whisper.load_model(model_size)
    result = model.transcribe(audio_path, language=language)
    return result.get("segments", [])


def build_video(
    images_dir: str,
    audio_path: str,
    output_path: str,
    language: str = "es",
    whisper_model: str = "base",
    font_path: str = "arial.ttf",
):
    valid_exts = {".jpg", ".jpeg", ".png", ".webp"}
    image_files = sorted(
        [
            str(p)
            for p in Path(images_dir).iterdir()
            if p.suffix.lower() in valid_exts
        ]
    )

    if not image_files:
        raise FileNotFoundError(f"No se encontraron imágenes válidas en: {images_dir}")

    print(f"[*] Procesando {len(image_files)} imágenes...")
    audio = AudioFileClip(audio_path)
    total_duration = audio.duration
    clip_duration = total_duration / len(image_files)

    # Crear clips de imagen con zoom suave (efecto Ken Burns)
    video_clips = []
    for img_path in image_files:
        frame = fit_image_9_16(img_path)
        clip = (
            ImageClip(frame)
            .with_duration(clip_duration)
            .resized(lambda t: 1.0 + 0.04 * (t / clip_duration))
            .with_position("center")
        )
        video_clips.append(clip)

    base_video = concatenate_videoclips(video_clips, method="compose")

    # Generar capas de subtítulos
    segments = generate_subtitles(audio_path, language=language, model_size=whisper_model)
    subtitle_clips = []

    for seg in segments:
        text = seg["text"].strip().upper()
        start = seg["start"]
        duration = seg["end"] - start
        if not text or duration <= 0:
            continue

        txt_clip = (
            TextClip(
                text=text,
                font=font_path,
                font_size=62,
                color="white",
                stroke_color="black",
                stroke_width=4,
                method="caption",
                size=(TARGET_W - 140, None),
                text_align="center",
            )
            .with_start(start)
            .with_duration(duration)
            .with_position(("center", TARGET_H * 0.72))
        )
        subtitle_clips.append(txt_clip)

    print("[*] Componiendo video final y mezclando audio...")
    audio_faded = audio.with_effects([afx.AudioFadeOut(1.5)])
    final_video = CompositeVideoClip(
        [base_video, *subtitle_clips], size=(TARGET_W, TARGET_H)
    ).with_audio(audio_faded)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    final_video.write_videofile(
        output_path,
        fps=30,
        codec="libx264",
        audio_codec="aac",
        preset="medium",
        threads=4,
    )
    print(f"[+] Video exportado exitosamente en: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="VerticalForge: Generador automatizado de Reels/Shorts 9:16 con subtítulos IA."
    )
    parser.add_argument("--images", required=True, help="Carpeta con las imágenes de entrada")
    parser.add_argument("--audio", required=True, help="Ruta del archivo de voz/audio (.mp3, .wav)")
    parser.add_argument("--output", default="output/reel.mp4", help="Ruta del video MP4 resultante")
    parser.add_argument("--lang", default="es", help="Idioma para subtítulos (ej. es, en)")
    parser.add_argument("--model", default="base", help="Tamaño del modelo Whisper (tiny, base, small)")
    parser.add_argument("--font", default="arial.ttf", help="Ruta a fuente .ttf para subtítulos")

    args = parser.parse_args()
    build_video(
        images_dir=args.images,
        audio_path=args.audio,
        output_path=args.output,
        language=args.lang,
        whisper_model=args.model,
        font_path=args.font,
    )
