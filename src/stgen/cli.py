import argparse
import pathlib

import ffmpeg
import stable_whisper


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Transcribe audio files using stable_whisper."
    )

    parser.add_argument(
        "-a",
        "--audio",
        type=str,
        help="Path to the audio file to transcribe.",
    )
    parser.add_argument(
        "-s",
        "--subtitle",
        type=str,
        help="SRT input/output path.",
    )
    parser.add_argument(
        "-v",
        "--video",
        type=str,
        help="Path to the video file.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        help="video output path (default: output.mp4).",
    )
    parser.add_argument(
        "-g",
        "--align",
        type=str,
        help="Path to the alignment file (e.g., .json) for the audio.",
    )
    parser.add_argument(
        "-l",
        "--language",
        type=str,
        help="Language of the audio file.",
    )

    args = parser.parse_args()

    audio_path = pathlib.Path(args.audio).expanduser() if args.audio else None
    subtitle_path = pathlib.Path(args.subtitle).expanduser() if args.subtitle else None
    video_path = pathlib.Path(args.video).expanduser() if args.video else None
    align_path = pathlib.Path(args.align).expanduser() if args.align else None
    output_path = pathlib.Path(args.output).expanduser() if args.output else None
    language = args.language if args.language else "en"

    if audio_path is not None:
        if not audio_path.is_file():
            parser.error(f"Audio file '{audio_path}' does not exist.")

        if align_path is not None:
            if not align_path.is_file():
                parser.error(f"Alignment file '{align_path}' does not exist.")

            text = align_path.read_text(encoding="utf-8").strip()

            if not text:
                parser.error(f"Transcript file '{align_path}' is empty.")

        model = stable_whisper.load_model(
            # "base",
            "large-v3",
            device="cpu",
        )

        if align_path is not None:
            result = model.align(
                str(audio_path),
                text,
                language=language,
                original_split=True,
                regroup=False,
            )
        else:
            result = model.transcribe(
                str(audio_path),
                language=language,
            )

        if subtitle_path is None:
            subtitle_path = pathlib.Path("subtitle.srt")

        subtitle_path.parent.mkdir(parents=True, exist_ok=True)
        result.to_srt_vtt(
            str(subtitle_path),
            word_level=True,
            tag=('<font color="#EE1C25">', "</font>"),
        )

    elif subtitle_path is None:
        parser.error("provide --audio, --subtitle, or both")

    if not subtitle_path.exists():
        parser.error(f"Subtitle file '{subtitle_path}' does not exist.")

    if video_path is not None:
        if not video_path.exists():
            parser.error(f"Video file '{video_path}' does not exist.")

        if output_path is None:
            output_path = pathlib.Path("output.mp4")

        if video_path.resolve() == output_path.resolve():
            parser.error("Output video path must differ from input video path.")

        output_path.parent.mkdir(parents=True, exist_ok=True)

        force_style_d = {
            "FontName": "Arial",
            "FontSize": "24",
            "BorderStyle": "1",
            "Outline": "2",
        }
        force_style = ",".join(f"{k}={v}" for k, v in force_style_d.items())

        ffmpeg_input = ffmpeg.input(str(video_path))
        (
            ffmpeg.output(
                ffmpeg_input.video.filter(
                    "subtitles",
                    str(subtitle_path),
                    force_style=force_style,
                ),
                ffmpeg_input.audio,
                str(output_path),
                vcodec="libx264",
                acodec="aac",
            )
            .overwrite_output()
            .run()
        )


if __name__ == "__main__":
    main()
