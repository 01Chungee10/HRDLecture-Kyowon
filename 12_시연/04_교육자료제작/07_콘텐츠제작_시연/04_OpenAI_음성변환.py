"""한국어 낭독 대본을 음성으로, 녹음을 텍스트로 바꿉니다."""
import argparse
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("tts", "stt"))
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error(f"입력 파일을 찾을 수 없습니다. {args.source}")
    if args.output.exists():
        parser.error("새 출력 파일명을 지정해 주세요.")
    expected_suffix = ".mp3" if args.task == "tts" else ".txt"
    if args.output.suffix.lower() != expected_suffix:
        parser.error(f"출력 파일 확장자는 {expected_suffix}로 지정해 주세요.")
    if not args.output.parent.is_dir():
        parser.error("출력 폴더를 먼저 만들어 주세요.")
    if not os.environ.get("OPENAI_API_KEY"):
        parser.error("터미널 세션에 OPENAI_API_KEY를 설정해 주세요.")

    try:
        from openai import OpenAI
    except ImportError:
        parser.error("python -m pip install -U openai 로 SDK를 설치해 주세요.")

    client = OpenAI(timeout=60.0, max_retries=0)
    with NamedTemporaryFile(dir=args.output.parent, delete=False) as transfer:
        staged = Path(transfer.name)
    try:
        if args.task == "tts":
            script = args.source.read_text(encoding="utf-8-sig").strip()
            if not script:
                parser.error("낭독할 문장이 필요합니다.")
            with client.audio.speech.with_streaming_response.create(
                model="gpt-4o-mini-tts",
                voice="coral",
                input=script,
                instructions="한국어 교육 안내 말투로, 수치와 단위를 또렷하게 읽습니다.",
                response_format="mp3",
            ) as result:
                result.stream_to_file(staged)
        else:
            with args.source.open("rb") as audio:
                result = client.audio.transcriptions.create(model="gpt-transcribe", file=audio)
            staged.write_text(result.text + "\n", encoding="utf-8")
        staged.rename(args.output)
    finally:
        staged.unlink(missing_ok=True)
    print(f"저장 완료 · {args.output}")


if __name__ == "__main__":
    main()
