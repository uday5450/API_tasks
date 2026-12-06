"""Download api_task.zip from the live server via terminal/CMD."""

from pathlib import Path
import re
import sys
import urllib.error
import urllib.request

DEFAULT_URL = "https://flutter.joingy.site"
CHUNK_SIZE = 64 * 1024  # 64 KB


def _extract_filename(content_disposition: str | None, fallback: str = "api_task.zip") -> str:
    """Extract filename from a Content-Disposition header if present."""
    if not content_disposition:
        return fallback
    match = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', content_disposition, re.IGNORECASE)
    if match:
        return Path(match.group(1).strip()).name or fallback
    return fallback


def download_zip(url: str = DEFAULT_URL, output_dir: str = ".") -> Path:
    """Stream the zip file from `url` into `output_dir` and return the saved path."""
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "python-zip-downloader/1.0"},
    )
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    with urllib.request.urlopen(request, timeout=60) as response:
        filename = _extract_filename(response.headers.get("Content-Disposition"))
        output_path = target_dir / filename
        total_size = int(response.headers.get("Content-Length") or 0)
        downloaded = 0

        with output_path.open("wb") as out_file:
            while True:
                chunk = response.read(CHUNK_SIZE)
                if not chunk:
                    break
                out_file.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    percent = (downloaded / total_size) * 100
                    print(
                        f"\rDownloading {filename}: {downloaded / (1024 * 1024):.2f} / "
                        f"{total_size / (1024 * 1024):.2f} MB ({percent:.1f}%)",
                        end="",
                        flush=True,
                    )
                else:
                    print(
                        f"\rDownloading {filename}: {downloaded / (1024 * 1024):.2f} MB",
                        end="",
                        flush=True,
                    )

    print(f"\nSaved to: {output_path.resolve()}")
    return output_path


def main() -> int:
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "."

    try:
        download_zip(url=url, output_dir=output_dir)
        return 0
    except urllib.error.HTTPError as exc:
        print(f"HTTP error {exc.code}: {exc.reason}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Connection failed: {exc.reason}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
