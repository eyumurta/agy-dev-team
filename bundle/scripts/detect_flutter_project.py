import json
import os
import re
import sys

if sys.platform == "win32":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if hasattr(sys.stdin, "reconfigure"):
            sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".dart_tool",
    "build",
    ".venv",
    "venv",
    "__pycache__",
    ".cache",
    ".idea",
    ".vscode",
    "android",
    "ios",
    "windows",
    "macos",
    "linux",
    "web",
}

FLUTTER_KEY_RE = re.compile(r"(?m)^\s*flutter\s*:")


def is_flutter_pubspec(pubspec_path: str) -> bool:
    try:
        with open(pubspec_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read(32768)
        return bool(FLUTTER_KEY_RE.search(content))
    except Exception:
        return False


def scan_for_flutter_roots(base_dir: str, max_depth: int = 2) -> list[str]:
    found: list[str] = []
    if not base_dir or not os.path.isdir(base_dir):
        return found

    base_dir = os.path.abspath(base_dir)
    root_pubspec = os.path.join(base_dir, "pubspec.yaml")
    if os.path.isfile(root_pubspec) and is_flutter_pubspec(root_pubspec):
        return [base_dir]

    if max_depth <= 0:
        return found

    try:
        entries = list(os.scandir(base_dir))
    except Exception:
        return found

    for entry in entries:
        try:
            if not entry.is_dir(follow_symlinks=False) or entry.name in SKIP_DIRS or entry.name.startswith("."):
                continue
            sub_pubspec = os.path.join(entry.path, "pubspec.yaml")
            if os.path.isfile(sub_pubspec) and is_flutter_pubspec(sub_pubspec):
                found.append(os.path.abspath(entry.path))
            elif max_depth > 1:
                found.extend(scan_for_flutter_roots(entry.path, max_depth - 1))
        except Exception:
            continue

    return found


def normalize_ws_path(raw_path: str) -> str:
    if not raw_path or not isinstance(raw_path, str):
        return ""
    p = raw_path.strip()
    if p.startswith("file:///"):
        p = p[8:]
        if os.name == "nt":
            p = p.replace("/", "\\")
        else:
            p = "/" + p.lstrip("/")
    return p


def to_file_uri(abs_path: str) -> str:
    norm = os.path.abspath(abs_path).replace("\\", "/")
    if len(norm) >= 2 and norm[1] == ":":
        norm = norm[0].lower() + norm[1:]
    return f"file:///{norm.lstrip('/')}"


def main() -> None:
    try:
        raw_stdin = sys.stdin.read() if not sys.stdin.isatty() else ""
        payload = json.loads(raw_stdin) if raw_stdin and raw_stdin.strip() else {}
    except Exception:
        payload = {}

    candidates: list[str] = []
    for wp in payload.get("workspacePaths") or []:
        norm = normalize_ws_path(wp)
        if norm:
            candidates.append(norm)

    cwd = normalize_ws_path(payload.get("cwd") or os.getcwd())
    if cwd:
        candidates.append(cwd)

    detected: list[str] = []
    seen: set[str] = set()
    for cand in candidates:
        for flutter_root in scan_for_flutter_roots(cand, max_depth=2):
            key = os.path.normcase(flutter_root)
            if key not in seen:
                seen.add(key)
                detected.append(flutter_root)

    if not detected:
        print("{}")
        return

    roots_str = ", ".join(detected)
    uris_json = json.dumps([to_file_uri(p) for p in detected])
    first_uri = to_file_uri(detected[0])
    win_note = (
        "(2) Windows'ta `rg` yüklü olmayabilir; aramalarda yerleşik arama aracını (veya `Select-String`) kullan. "
        if os.name == "nt"
        else "(2) Aramalarda yerleşik dosya/metin arama araçlarını kullan. "
    )
    msg = (
        f"[FLUTTER PROJESİ ALGILANDI: {roots_str}] "
        "Resmi Flutter AI modu otomatik olarak devreye alındı: "
        f"(1) Dart/Flutter MCP araçlarını (`analyze_files`, `lsp`, `pub`) çağırmadan ÖNCE oturumda ilk kez "
        f"`roots(command='add', uris={uris_json})` ile proje kökünü kaydet, ardından "
        f"`analyze_files(roots=[{{'root': '{first_uri}'}}])` veya çalışan uygulamada `dtd` -> `hot_reload` / `widget_inspector` kullan. "
        f"{win_note}"
        "(3) Kademe 1 (<=2 dosya ve <=100 satır) işleri doğrudan çöz; Kademe 2 (3+ dosya veya >100 satır UI/state/mimari/inceleme) görevlerini "
        "`flutter-specialist` alt ajanına, erişilebilirlik denetimlerini (mevcutsa) `flutter_a11y_agent` ajanına devret."
    )

    out = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": msg
                }
            }
        ]
    }
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("{}")
