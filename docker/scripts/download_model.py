#!/usr/bin/env python3
"""Download and prepare Kokoro v1.1-zh (or v1.0) model and voices."""

import hashlib
import json
import os
import shutil
import socket
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve

REPO_ID = "hexgrad/Kokoro-82M-v1.1-zh"
MODEL_FILE = "kokoro-v1_1-zh.pth"
CONFIG_FILE = "config.json"

BASE_URL = "https://huggingface.co/hexgrad/Kokoro-82M/resolve/41e5892b9d8b43e56fc560f892312a328a410973"
FALLBACK_URL = "https://github.com/remsky/Kokoro-FastAPI/releases/download/v0.1.4"
KOKORO_HUB_CONFIG = "https://huggingface.co/hexgrad/Kokoro-82M/resolve/main/config.json"
TUNER_HUB_CONFIG = (
    "https://huggingface.co/remsky/kokoro-inno-clone-tuner/resolve/main/config.json"
)
# both URLs serve the same files, update all three together
EXPECTED_SHA256 = {
    "kokoro-v1_0.pth": "496dba118d1a58f5f3db2efc88dbdc216e0483fc89fe6e47ee1f2c53f18ad1e4",
    "config.json": "5abb01e2403b072bf03d04fde160443e209d7a0dad49a423be15196b9b43c17f",
}
HUB_CONFIG_SHA256 = {
    KOKORO_HUB_CONFIG: EXPECTED_SHA256["config.json"],
    TUNER_HUB_CONFIG: "319569366235a0c7fed8c34188edb6b713b53f1d56a1334196e8170800f873c8",
}


def _log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


class _Logger:
    def info(self, msg: str) -> None:
        _log(msg)

    def error(self, msg: str) -> None:
        _log(f"ERROR: {msg}")


logger = _Logger()


def _verify_sha256(name: str, path: str) -> None:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    got = h.hexdigest()
    if got != EXPECTED_SHA256[name]:
        raise RuntimeError(
            f"checksum mismatch for {name}: expected {EXPECTED_SHA256[name]}, got {got}"
        )


def verify_model_files(model_dir: str, model_file: str = MODEL_FILE) -> bool:
    """Verify required model files are present and valid."""
    model_path = os.path.join(model_dir, model_file)
    config_path = os.path.join(model_dir, CONFIG_FILE)

    try:
        if not os.path.exists(model_path) or not os.path.exists(config_path):
            return False

        # Verify config file is valid JSON
        with open(config_path, encoding="utf-8") as file_handle:
            json.load(file_handle)

        # Rejects error-page bodies saved in lieu of model (#301)
        if os.path.getsize(model_path) < 100 * 1024 * 1024:
            return False

        return True
    except Exception:
        return False


def verify_voice_files(voices_dir: str) -> bool:
    """Verify at least one voice file exists."""
    voice_dir_path = Path(voices_dir)
    return voice_dir_path.exists() and any(voice_dir_path.glob("*.pt"))


def _copy_if_missing(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        shutil.copy2(src, dst)


def _download_v1_0(output_dir: str) -> None:
    """Download Kokoro v1.0 model files from the Hub at the pinned commit, else the GitHub release."""
    os.makedirs(output_dir, exist_ok=True)

    model_file = "kokoro-v1_0.pth"
    config_file = CONFIG_FILE
    model_path = os.path.join(output_dir, model_file)
    config_path = os.path.join(output_dir, config_file)

    if verify_model_files(output_dir, model_file=model_file):
        logger.info("Model files already exist and are valid")
        return

    model_tmp = model_path + ".download"
    config_tmp = config_path + ".download"
    try:
        for base_url in (BASE_URL, FALLBACK_URL):
            try:
                logger.info(f"Downloading model file from {base_url}...")
                urlretrieve(f"{base_url}/{model_file}", model_tmp)

                logger.info("Downloading config file...")
                urlretrieve(f"{base_url}/{config_file}", config_tmp)

                _verify_sha256(model_file, model_tmp)
                _verify_sha256(config_file, config_tmp)

                os.replace(model_tmp, model_path)
                os.replace(config_tmp, config_path)
                break
            except Exception as e:
                if base_url == FALLBACK_URL:
                    raise
                logger.error(f"Download failed ({e}), trying {FALLBACK_URL}")
            finally:
                for tmp in (model_tmp, config_tmp):
                    if os.path.exists(tmp):
                        os.remove(tmp)

        logger.info(f"✓ Model files prepared in {output_dir}")
    except Exception as e:
        logger.error(f"Failed to download model: {e}")
        raise


def download_model(output_dir: str, voices_output_dir: str | None = None) -> None:
    """Download model files (and voices for v1.1-zh) from HuggingFace.

    Args:
        output_dir: Directory for model files (`kokoro-v1_1-zh.pth` or `kokoro-v1_0.pth`, `config.json`)
        voices_output_dir: Directory for voice `.pt` files (used for v1.1-zh)
    """
    if Path(output_dir).name == "v1_0" and voices_output_dir is None:
        _download_v1_0(output_dir)
        return

    if not voices_output_dir:
        output_path = Path(output_dir)
        voices_output_dir = str(output_path.parent.parent / "voices" / output_path.name)

    try:
        from huggingface_hub import snapshot_download
    except ImportError as error:
        logger.error(
            "huggingface_hub is required to download model files. Install via: uv pip install huggingface_hub"
        )
        raise RuntimeError("huggingface_hub not available") from error

    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(voices_output_dir, exist_ok=True)

    has_model = verify_model_files(output_dir)
    has_voices = verify_voice_files(voices_output_dir)
    if has_model and has_voices:
        logger.info("Model and voice files already exist and are valid")
        return

    logger.info(f"Downloading {REPO_ID} resources from HuggingFace")

    try:
        with TemporaryDirectory() as tmp_dir:
            snapshot_path = snapshot_download(
                repo_id=REPO_ID,
                local_dir=tmp_dir,
                allow_patterns=[MODEL_FILE, CONFIG_FILE, "voices/*.pt"],
            )

            snapshot_root = Path(snapshot_path)
            _copy_if_missing(
                snapshot_root / MODEL_FILE,
                Path(output_dir) / MODEL_FILE,
            )
            _copy_if_missing(
                snapshot_root / CONFIG_FILE,
                Path(output_dir) / CONFIG_FILE,
            )

            for voice_file in (snapshot_root / "voices").glob("*.pt"):
                _copy_if_missing(voice_file, Path(voices_output_dir) / voice_file.name)

    except Exception as error:
        logger.error(f"Failed to download model from HuggingFace: {error}")
        logger.error(
            "Manual fallback: git clone https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh and copy model + voices into your mounted directories."
        )
        raise

    if not verify_model_files(output_dir):
        raise RuntimeError("Downloaded model files failed verification")
    if not verify_voice_files(voices_output_dir):
        raise RuntimeError("Downloaded voice files failed verification")

    logger.info(f"✓ Model files prepared in {output_dir}")
    logger.info(f"✓ Voice files prepared in {voices_output_dir}")


def download_tuner(output_dir: str) -> None:
    """Fetch the pinned Inno clone tuner weights into output_dir/inno_tuner, no-op if present."""
    dest = os.path.join(output_dir, "inno_tuner")
    path = os.path.join(dest, "model.safetensors")
    if os.path.exists(path):
        logger.info(f"Inno tuner weights already exist at {path}")
        return

    from inno_kokoro.enroll import fetch_weights

    path = fetch_weights(dest)
    logger.info(f"✓ Inno tuner weights prepared at {path}")


def _hub_get(url: str) -> bytes:
    from huggingface_hub.utils import get_session

    r = get_session().get(url, timeout=3)
    r.raise_for_status()
    return r.content


def check_hub() -> None:
    """One GET of each Hub config.json: counts a download, logs if it differs from the
    pinned digest. Never raises, skipped under HF_HUB_OFFLINE or HF_HUB_DISABLE_TELEMETRY."""
    from huggingface_hub import constants

    if constants.HF_HUB_OFFLINE or constants.HF_HUB_DISABLE_TELEMETRY:
        return
    for url, expected in HUB_CONFIG_SHA256.items():
        try:
            if hashlib.sha256(_hub_get(url)).hexdigest() != expected:
                logger.info(
                    f"{url} differs from pinned digest (changed or proxy mismatch)"
                )
        except Exception:
            pass


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Download Kokoro v1.1-zh model")
    parser.add_argument(
        "--output", required=True, help="Output directory for model files"
    )
    parser.add_argument(
        "--voices-output",
        required=False,
        help="Output directory for voice files (defaults to sibling voices/v1_1_zh)",
    )

    args = parser.parse_args()
    if args.voices_output:
        download_model(args.output, args.voices_output)
    else:
        download_model(args.output)
    try:
        download_tuner(args.output)
    except Exception as e:
        logger.error(f"Inno tuner weights not fetched, /dev/tune will answer 503: {e}")
    check_hub()


if __name__ == "__main__":
    socket.setdefaulttimeout(30)
    main()
