# IMPORT & INSTALL AUTOMATION
"""
LOGIC INSTALL & IMPORT - Auto-Import & Kompatibilitaets-Check fuer Python-Module

Implementiert exakt die Spezifikation aus ablauf_logik_skizze.txt:
  - reine log-basierte Persistenz (keine Zweitdateien)
  - proaktiver Hardware-Vorfilter ueber CPU_FLAGS + CPU_CAPABILITY_TAGS
  - Label-basierte Regex-Extraktion beim Log-Parsen (kein Escaping noetig)
  - Hybrid-Audit: IMPORT_OK wird pro PC_ID+Modul nur einmal geloggt
  - VC++-Redistributable: nur Erkennung + Hinweistext, kein Auto-Install
"""

# CHAPTER 0: BOOTSTRAP-IMPORTE
import ctypes
import datetime as _dt
import hashlib
import importlib
import os
import platform
import re
import subprocess
import sys
import warnings
from pathlib import Path

import psutil


# CHAPTER 1: IMPORT ARCHITECTURE & SYSTEM REQUIREMENTS
# Extended Tuple Structure: (Import Name, Alias, Pip Install Name, version_constraint, patterns_filterung)

LIBRARY_IMPORT = [
    # Standard-Bibliotheken & System-Utilities
    ("os",), ("sys",), ("importlib",), ("platform",), ("ctypes",),
    ("re",), ("time",), ("hashlib",), ("sqlite3",), ("threading",), ("queue",), ("ast",),
    ("subprocess",), ("logging",), ("pathlib",), ("datetime",), ("typing",), ("dataclasses",), ("shutil",),
    ("glob",), ("psutil",), ("requests",), ("string",),

    # Data Science, Statistik & Visualisierung
    ("numpy", "np"), ("pandas", "pd"), ("scipy",), ("seaborn", "sns"), ("plotly",), ("graphviz",),

    # Netz & Web-Utilities
    ("requests",), ("urllib.request",), ("fake_useragent", None, "fake-useragent"), ("bs4", None, "beautifulsoup4"), ("googlesearch", None, "googlesearch-python"),

    # AI, LLM & Hubs
    ("ollama",), ("pandasai",), ("huggingface_hub",), ("pydantic",), ("dotenv", None, "python-dotenv"),

    # Vektor-Suche & NLP
    ("nltk",), ("spacy",), ("transformers",), ("vaderSentiment",), ("textblob",), ("faiss", None, "faiss-cpu", None, ["AVX2"]),

    # Vision & Deep Learning
    ("cv2", None, "opencv-python"), ("PIL", None, "Pillow"),
    ("torch", None, "torch", None, ["AVX2"]),
    ("torchvision", None, "torchvision", None, ["AVX2"]),
    ("tensorflow", None, "tensorflow", "==2.10.0", ["AVX", "AVX2", "0x45a", "WinError 1114"]),

    # Geodaten
    ("osmnx",), ("geopandas",), ("pyproj",), ("shapely",), ("folium",),

    # Machine Learning & Time Series
    ("xgboost",), ("h2o",), ("prophet",), ("pmdarima",), ("shap",), ("sweetviz",), ("ydata_profiling", None, "ydata-profiling"),

    # Audio & Interaktivitaet
    ("wave",), ("pyautogui",), ("pyaudio",), ("pyttsx3",), ("ipywidgets", "widgets"), ("IPython.display",), ("streamlit", "st"),
]

# Extended Tuple Structure: (Module, Import Target, Alias, Pip Install Name, version_constraint, patterns_filterung)
LIBRARY_FROM = [
    # System & Grundlagen
    ("pathlib", "Path"),
    ("datetime", "datetime"),
    ("typing", ["Optional", "Dict", "List", "Tuple", "Any", "Union"]),
    ("dataclasses", ["dataclass", "field"]),

    # Deep Learning & Torch
    ("torch.nn.functional", "F", None, "torch", None, ["AVX2"]),

    # AI & Lokale LLMs / Transformers
    ("huggingface_hub", "hf_hub_download"),
    ("transformers", ["AutoModelForCausalLM", "AutoTokenizer"]),
    ("llama_cpp", "Llama", None, "llama-cpp-python", None, ["AVX2", "AVX512"]),
    ("faster_whisper", "WhisperModel", None, "faster-whisper", None, ["AVX2"]),

    # NLP & Textbereinigung
    ("nltk.corpus", "stopwords"),
    ("nltk.tokenize", "word_tokenize"),
    ("sentence_transformers", "SentenceTransformer"),
    ("sklearn.feature_extraction.text", "TfidfVectorizer"),
    ("bertopic", "BERTopic"),

    # Vision & Dokumente
    ("PIL", ["Image", "ImageGrab"], None, "Pillow"),
    ("PyPDF2", "PdfReader"),
    ("bs4", "BeautifulSoup", None, "beautifulsoup4"),

    # Datenbanken & ORM
    ("sqlalchemy", ["create_engine", "Column", "Integer", "String"]),
    ("psycopg2", "connect", None, "psycopg2-binary"),

    # UI & Notebook Display
    ("IPython.display", ["display", "HTML", "Audio", "clear_output"]),
]

LOG_FILE_NAME = "LOG_ai_loghic_agent_LOG.log"
MAX_RETRIES = 2

# Feste Whitelist: entscheidet, ob ein patterns_filterung-Eintrag proaktiv
# (Faehigkeits-Tag) oder reaktiv (Fehlertext-Muster) behandelt wird.
CPU_CAPABILITY_TAGS = {"AVX", "AVX2", "AVX512", "FMA", "BMI2", "SSE4"}

# Globale reaktive Fehlertext-Muster (gelten fuer JEDES Modul zusaetzlich
# zu dessen eigenen patterns_filterung-Fehlertext-Eintraegen).
ERROR_PATTERNS = [
    r"0x45[aA]",
    r"WinError 1114",
    r"DllMain returned false",
    r"Illegal instruction",
    r"AVX[2]?",
    r"instruction set",
    r"not a valid Win32 application",
    r"wrong ELF class",
    r"c10\.dll",
    r"_pywrap_tensorflow_internal",
]

VC_REDIST_HINT_VERSION = "14.38.33130 (Visual C++ 2015-2022, x64) oder neuer"


# CHAPTER 2: PROJECT ROOT & LOG-PFAD
def get_project_root() -> Path:
    """Sucht rekursiv nach dem Projektverzeichnis."""
    current_dir = Path.cwd()
    search_dir = current_dir
    for _ in range(7):
        if (search_dir / "src").is_dir():
            return search_dir
        if search_dir.name == "src":
            return search_dir.parent
        if search_dir.parent == search_dir:
            break
        search_dir = search_dir.parent
    return current_dir


PROJECT_ROOT = get_project_root()
LOGS_DIR = PROJECT_ROOT / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)
TARGET_LOG_PATH = LOGS_DIR / LOG_FILE_NAME


# CHAPTER 3: LOG WRITER / PARSER 
def _now_stamp() -> str:
    n = _dt.datetime.now()
    return f"{n.year},{n.month:02d},{n.day:02d},{n.hour:02d},{n.minute:02d},{n.second:02d}"


def write_log(pc_id: str, phase: str, event: str, module: str = "-", detail: str = "-", versuch: str = "-") -> None:
    """Einziger Schreibpunkt fuer das Log."""
    line = f"[{pc_id}]|[{_now_stamp()}]|[{phase}]|EVENT={event}|MODULE={module}|DETAIL={detail}|VERSUCH={versuch}"
    try:
        with TARGET_LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception as e:
        print(f"[LOG WRITE ERROR] {e}", file=sys.stderr)
    if event in ("BANNED", "INSTALL_FAIL", "RETRY_EXHAUSTED", "INLINE_REPAIR_FAIL", "SKIP_HW"):
        print(f"[IMPORT] {line}")


_LOG_LINE_RE = re.compile(
    r"^\[(?P<pc_id>[^\]]+)\]\|\[(?P<ts>[^\]]+)\]\|\[(?P<phase>[^\]]+)\]\|"
    r"EVENT=(?P<event>[^|]*)\|MODULE=(?P<module>[^|]*)\|"
    r"DETAIL=(?P<detail>.*)\|VERSUCH=(?P<versuch>[^|]*)$"
)


def parse_log_lines() -> list:
    """Liest das komplette Log ein, eine Regex pro Zeile (kein naiver Split)."""
    if not TARGET_LOG_PATH.exists():
        return []
    entries = []
    try:
        with TARGET_LOG_PATH.open("r", encoding="utf-8", errors="replace") as f:
            for raw_line in f:
                m = _LOG_LINE_RE.match(raw_line.strip())
                if m:
                    entries.append(m.groupdict())
    except Exception as e:
        print(f"[LOG PARSE ERROR] {e}", file=sys.stderr)
    return entries


# CHAPTER 4: HARDWARE_INFORMATION
def _detect_cpu_flags() -> set:
    """
    Proaktive Erkennung unterstuetzter Instruction-Sets, plattformabhaengig.
    Behebt den Vorgaenger-Bug (Skizze Abschnitt 9, Punkt 1): dort wurde
    unter Windows/macOS IMMER True zurueckgegeben, der Vorfilter war
    dort also faktisch wirkungslos.
    """
    flags = set()
    system = platform.system()

    if system == "Linux":
        try:
            with open("/proc/cpuinfo", "r") as f:
                content = f.read().lower()
            flag_line = next((l for l in content.splitlines() if l.startswith("flags")), "")
            tokens = set(flag_line.split(":", 1)[-1].split())
            if "avx" in tokens:
                flags.add("AVX")
            if "avx2" in tokens:
                flags.add("AVX2")
            if "avx512f" in tokens:
                flags.add("AVX512")
            if "fma" in tokens:
                flags.add("FMA")
            if "bmi2" in tokens:
                flags.add("BMI2")
            if "sse4_1" in tokens or "sse4_2" in tokens:
                flags.add("SSE4")
        except Exception:
            pass

    elif system == "Windows":
        try:
            PF_AVX_INSTRUCTIONS_AVAILABLE = 17
            PF_AVX2_INSTRUCTIONS_AVAILABLE = 40
            PF_AVX512F_INSTRUCTIONS_AVAILABLE = 41
            k32 = ctypes.windll.kernel32
            if k32.IsProcessorFeaturePresent(PF_AVX_INSTRUCTIONS_AVAILABLE):
                flags.add("AVX")
            if k32.IsProcessorFeaturePresent(PF_AVX2_INSTRUCTIONS_AVAILABLE):
                flags.add("AVX2")
            if k32.IsProcessorFeaturePresent(PF_AVX512F_INSTRUCTIONS_AVAILABLE):
                flags.add("AVX512")
        except Exception:
            pass

    elif system == "Darwin":
        try:
            out = subprocess.run(
                ["sysctl", "-n", "machdep.cpu.features", "machdep.cpu.leaf7_features"],
                capture_output=True, text=True, timeout=3
            )
            combined = f" {out.stdout.upper()} "
            if "AVX2" in combined:
                flags.add("AVX2")
            if " AVX1.0 " in combined or " AVX " in combined:
                flags.add("AVX")
            if "FMA" in combined:
                flags.add("FMA")
            if "BMI2" in combined:
                flags.add("BMI2")
            if "SSE4.1" in combined or "SSE4.2" in combined:
                flags.add("SSE4")
        except Exception:
            pass

    return flags


def _detect_gpu_ram() -> float:
    """Rein informativ (Skizze Entscheidung 5, kein Vorfilter). Best-effort via nvidia-smi."""
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=3
        )
        if out.returncode == 0 and out.stdout.strip():
            mb = float(out.stdout.strip().splitlines()[0])
            return round(mb / 1024, 1)
    except Exception:
        pass
    return 0.0


def get_hardware_information() -> dict:
    """Erfasst HARDWARE_INFORMATION exakt nach Abschnitt 1 der Ablauf-Skizze."""
    try:
        core = os.cpu_count() or 0
    except Exception:
        core = 0
    try:
        ram_gb = round(psutil.virtual_memory().total / (1024 ** 3), 1)
    except Exception:
        ram_gb = 0.0

    return {
        "CORE": core,
        "RAM": ram_gb,
        "GPU_RAM": _detect_gpu_ram(),
        "PLATFORM": platform.system(),
        "OS_BITNESS": "64bit" if sys.maxsize > 2 ** 32 else "32bit",
        "CPU_ARCH": platform.machine(),
        "CPU_FLAGS": _detect_cpu_flags(),
    }


def compute_hw_hash(hw_info: dict) -> str:
    """HW_HASH-Basis (Skizze Abschnitt 1, Entscheidung 2): OHNE MAC/RAM/GPU_RAM."""
    basis = f"{hw_info['CPU_ARCH']}|{hw_info['PLATFORM']}|{hw_info['OS_BITNESS']}|{hw_info['CORE']}"
    return hashlib.sha1(basis.encode("utf-8")).hexdigest()[:8]


# CHAPTER 5: PC_ID VERGABE
def get_or_register_pc_id() -> str:
    """
    Erfasst die aktuelle Hardware, sucht im Log nach passendem HW_HASH.
    Bekannt  -> PC_ID uebernehmen, EVENT=HW_KNOWN loggen.
    Unbekannt -> naechste freie PC<N> vergeben, EVENT=HW_NEW loggen.
    """
    hw_info = get_hardware_information()
    hw_hash = compute_hw_hash(hw_info)

    entries = parse_log_lines()
    known_hash_to_pc = {}
    max_n = 0

    for e in entries:
        if e["phase"] == "HARDWARE" and e["event"] in ("HW_NEW", "HW_KNOWN"):
            m = re.search(r"hash:([0-9a-fA-F]+)", e["detail"])
            if m:
                known_hash_to_pc.setdefault(m.group(1), e["pc_id"])
            num_match = re.match(r"PC(\d+)$", e["pc_id"])
            if num_match:
                max_n = max(max_n, int(num_match.group(1)))

    if hw_hash in known_hash_to_pc:
        pc_id = known_hash_to_pc[hw_hash]
        write_log(pc_id, "HARDWARE", "HW_KNOWN", detail=f"hash:{hw_hash}")
        return pc_id

    pc_id = f"PC{max_n + 1}"
    flags_str = ";".join(sorted(hw_info["CPU_FLAGS"])) or "-"
    detail = (
        f"hash:{hw_hash},arch:{hw_info['CPU_ARCH']},os:{hw_info['PLATFORM']},"
        f"bitness:{hw_info['OS_BITNESS']},core:{hw_info['CORE']},ram:{hw_info['RAM']},"
        f"gpu_ram:{hw_info['GPU_RAM']},flags:{flags_str}"
    )
    write_log(pc_id, "HARDWARE", "HW_NEW", detail=detail)
    return pc_id


PC_ID = get_or_register_pc_id()
write_log(PC_ID, "SESSION", "SESSION_START")

_HW_INFO = get_hardware_information()
_CPU_FLAGS = _HW_INFO["CPU_FLAGS"]


# CHAPTER 6: MODUL-STATUS AUS DEM LOG REKONSTRUIEREN
def build_status_table(pc_id: str) -> dict:
    """
    { top_level_import_name: {"status": str, "retry_count": int} }
    Status-Begriffe exakt nach Abschnitt 3: UNKNOWN, HW_INCOMPATIBLE, OK,
    RETRYING, BANNED, RETRY_EXHAUSTED.
    """
    table = {}
    for e in parse_log_lines():
        if e["pc_id"] != pc_id or e["module"] in ("-", ""):
            continue
        mod = e["module"]
        event = e["event"]
        versuch = e["versuch"]
        row = table.setdefault(mod, {"status": "UNKNOWN", "retry_count": 0})

        if event == "SKIP_HW":
            row["status"] = "HW_INCOMPATIBLE"
        elif event in ("IMPORT_OK", "INLINE_REPAIR_OK"):
            row["status"] = "OK"
        elif event == "BANNED":
            row["status"] = "BANNED"
        elif event == "RETRY_EXHAUSTED":
            row["status"] = "RETRY_EXHAUSTED"
        elif event == "RETRY":
            row["status"] = "RETRYING"
            if versuch.isdigit():
                row["retry_count"] = int(versuch)
            else:
                row["retry_count"] += 1
    return table


STATUS_TABLE = build_status_table(PC_ID)


# CHAPTER 7: PROAKTIVER VORFILTER
def split_patterns(patterns):
    """Teilt patterns_filterung in Faehigkeits-Tags (proaktiv) und Fehlertext-Muster (reaktiv)."""
    if not patterns:
        return [], []
    caps = [p for p in patterns if str(p).upper() in CPU_CAPABILITY_TAGS]
    err_texts = [p for p in patterns if str(p).upper() not in CPU_CAPABILITY_TAGS]
    return caps, err_texts


def check_capability_compatibility(cap_tags):
    """Prueft Faehigkeits-Tags gegen die tatsaechlich erkannten CPU_FLAGS."""
    missing = [t for t in cap_tags if str(t).upper() not in _CPU_FLAGS]
    return (len(missing) == 0), missing


# CHAPTER 8: REAKTIVE FEHLERANALYSE
def is_known_error_pattern(err_msg: str, extra_patterns) -> str:
    """Prueft err_msg gegen ERROR_PATTERNS + modul-eigene Fehlertext-Muster.
    Gibt das zuerst gematchte Muster zurueck, sonst None."""
    all_patterns = list(ERROR_PATTERNS) + [str(p) for p in (extra_patterns or [])]
    for pattern in all_patterns:
        if re.search(pattern, err_msg, re.IGNORECASE):
            return pattern
    return None


def build_vcredist_hint(err_msg: str) -> str:
    """Nur Hinweistext, KEIN Auto-Install."""
    if platform.system() != "Windows":
        return None
    if re.search(r"1114|DllMain returned false|vcruntime|msvcp", err_msg, re.IGNORECASE):
        return (
            f"Bitte installiere Microsoft Visual C++ Redistributable "
            f"Version {VC_REDIST_HINT_VERSION}."
        )
    return None


# CHAPTER 9: PLATTFORM-SPEZIFISCHE PIP-NAMEN
def get_platform_specific_pip_name(mod_name: str, default_pip_pkg: str, version_spec=None) -> str:
    if mod_name == "tensorflow" and platform.system() == "Darwin" and platform.machine() == "arm64":
        base = "tensorflow-macos"
    else:
        base = default_pip_pkg if default_pip_pkg else mod_name
    if version_spec:
        v_str = str(version_spec).strip()
        if not any(v_str.startswith(op) for op in ("==", "<", ">", "<=", ">=", "~=")):
            v_str = f"=={v_str}"
        return f"{base}{v_str}"
    return base


def install_package_isolated(pip_pkg: str, mod_name: str, force_reinstall: bool = False, timeout_sec: int = 300) -> bool:
    cmd = [sys.executable, "-m", "pip", "install", "--no-cache-dir", "--progress-bar", "ascii"]
    if force_reinstall:
        cmd.extend(["--upgrade", "--force-reinstall"])
    base_name = re.split(r"[=<>~]", pip_pkg, 1)[0].strip()
    if base_name in ("torch", "torchvision") and sys.platform == "win32":
        cmd.extend(["--index-url", "https://download.pytorch.org/whl/cpu"])
        cmd.append(pip_pkg)
    # 1. Log-Eintrag & Start-Meldung
    write_log(PC_ID, "INSTALL", "INSTALL_START", module=base_name, detail=f"pip_name:{pip_pkg}")
    print(f"\n[AGENT-PIP] Starte Download & Installation von: {pip_pkg} ...", flush=True)
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    try:
        process = subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1,env=env)
        if process.stdout:
            for line in iter(process.stdout.readline, ''):
                if line:
                    sys.stdout.write(f"  [pip] {line}")
                    sys.stdout.flush()
        process.wait(timeout=timeout_sec)
        if process.returncode == 0:
            importlib.invalidate_caches()
            write_log(PC_ID, "INSTALL", "INSTALL_COMPLETE", module=base_name, detail=f"pip_name:{pip_pkg}")
            print(f"\n[AGENT-PIP] Installation vollständig: {pip_pkg}\n", flush=True)
            return True
        else:
            write_log(PC_ID, "INSTALL", "INSTALL_FAIL", module=base_name, detail=f"returncode:{process.returncode}")
            print(f"\n[AGENT-PIP ERROR] Installation fehlgeschlagen für: {pip_pkg} (Code {process.returncode})\n", file=sys.stderr, flush=True)
            return False
    except subprocess.TimeoutExpired:
        process.kill()
        write_log(PC_ID, "INSTALL", "INSTALL_TIMEOUT", module=base_name, detail=f"timeout:{timeout_sec}s")
        print(f"\n[AGENT-PIP ERROR] Timeout ({timeout_sec}s) überschritten bei: {pip_pkg}\n", file=sys.stderr, flush=True)
        return False
    except Exception as e:
        write_log(PC_ID, "INSTALL", "INSTALL_FAIL", module=base_name, detail=str(e))
        print(f"\n[AGENT-PIP ERROR] Unerwarteter Fehler: {e}\n", file=sys.stderr, flush=True)
        return False


# CHAPTER 10: CORE-PIPELINE
def _top_level_name(mod_name: str) -> str:
    """Status-Schluessel: IMMER der Top-Level-Import-Name (Abschnitt 6, Punkt 4)."""
    return mod_name.split(".")[0]


def process_library_pipeline(import_list, from_list) -> None:
    global_scope = globals()


    def inject_into_scope(mod, entry, is_from_import):
        if is_from_import:
            targets = entry[1]
            alias = entry[2] if len(entry) > 2 and entry[2] else None
            if isinstance(targets, list):
                for t in targets:
                    global_scope[t] = getattr(mod, t, None)
            else:
                target_name = alias if alias else targets
                global_scope[target_name] = getattr(mod, targets, None)
        else:
            mod_name = entry[0]
            alias = entry[1] if len(entry) > 1 and entry[1] else None
            global_scope[alias if alias else mod_name] = mod


    def process_entry(entry, is_from_import: bool):
        mod_name = entry[0]
        base_pkg = _top_level_name(mod_name)
        if is_from_import:
            # Extended Tuple Structure: (Module, Import Target, Alias, Pip Install Name, version_constraint, patterns_filterung)
            pip_idx = 3
            version_idx = 4
            patterns_idx = 5
        else:
            # Extended Tuple Structure: (Import Name, Alias, Pip Install Name, version_constraint, patterns_filterung)
            pip_idx = 2
            version_idx = 3
            patterns_idx = 4
        raw_pip = entry[pip_idx] if len(entry) > pip_idx and entry[pip_idx] else base_pkg
        version_spec = entry[version_idx] if len(entry) > version_idx and entry[version_idx] else None
        patterns = entry[patterns_idx] if len(entry) > patterns_idx and entry[patterns_idx] else None
        row = STATUS_TABLE.setdefault(base_pkg, {"status": "UNKNOWN", "retry_count": 0})
        # [1] Status-Check aus Speicher
        if row["status"] in ("BANNED", "RETRY_EXHAUSTED", "HW_INCOMPATIBLE"):
            return
        if row["status"] == "OK":
            try:
                mod = importlib.import_module(mod_name)
                inject_into_scope(mod, entry, is_from_import)
            except Exception:
                pass
            return
        # [1b] Proaktiver Vorfilter: Faehigkeits-Tags vs. CPU_FLAGS
        cap_tags, err_texts = split_patterns(patterns)
        if cap_tags:
            compatible, missing = check_capability_compatibility(cap_tags)
            if not compatible:
                write_log(PC_ID, "FILTER", "SKIP_HW", module=base_pkg,
                          detail=f"benoetigt:{';'.join(missing)}")
                row["status"] = "HW_INCOMPATIBLE"
                return
        # [2] Lokaler Import-Versuch
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                mod = importlib.import_module(mod_name)
            if row["status"] != "OK":
                write_log(PC_ID, "IMPORT", "IMPORT_OK", module=base_pkg)
            row["status"] = "OK"
            inject_into_scope(mod, entry, is_from_import)
            return
        except Exception as e:
            err_msg = str(e)
        # [3] Fehler-Analyse: reaktive Muster
        matched = is_known_error_pattern(err_msg, err_texts)
        if matched:
            hint = build_vcredist_hint(err_msg)
            detail = f"matched_pattern:{matched}, {err_msg}"
            if hint:
                detail += f" | HINWEIS: {hint}"
            write_log(PC_ID, "INSTALL", "BANNED", module=base_pkg, detail=detail,
                      versuch=str(row["retry_count"]))
            row["status"] = "BANNED"
            return
        # Retry-Pruefung
        if row["retry_count"] >= MAX_RETRIES:
            write_log(PC_ID, "INSTALL", "RETRY_EXHAUSTED", module=base_pkg,
                      versuch=str(row["retry_count"]))
            row["status"] = "RETRY_EXHAUSTED"
            return
        # [4] Isolierter Pip-Install
        next_attempt = row["retry_count"] + 1
        pip_pkg = get_platform_specific_pip_name(base_pkg, raw_pip, version_spec)
        write_log(PC_ID, "INSTALL", "INSTALL_TRY", module=base_pkg,
                  detail=f"pip_name:{pip_pkg}", versuch=str(next_attempt))
        if not install_package_isolated(pip_pkg, base_pkg):
            write_log(PC_ID, "INSTALL", "INSTALL_FAIL", module=base_pkg,
                      detail=f"pip_name:{pip_pkg}", versuch=str(next_attempt))
            write_log(PC_ID, "INSTALL", "RETRY", module=base_pkg, versuch=str(next_attempt))
            row["status"] = "RETRYING"
            row["retry_count"] = next_attempt
            return
        write_log(PC_ID, "INSTALL", "INSTALL_OK", module=base_pkg, detail=f"pip_name:{pip_pkg}")
        # Re-Import Versuch
        try:
            mod = importlib.import_module(mod_name)
            write_log(PC_ID, "IMPORT", "IMPORT_OK", module=base_pkg)
            row["status"] = "OK"
            inject_into_scope(mod, entry, is_from_import)
            return
        except Exception as post_err:
            post_err_str = str(post_err)
        matched = is_known_error_pattern(post_err_str, err_texts)
        if matched:
            hint = build_vcredist_hint(post_err_str)
            detail = f"matched_pattern:{matched}, {post_err_str}"
            if hint:
                detail += f" | HINWEIS: {hint}"
            write_log(PC_ID, "INSTALL", "BANNED", module=base_pkg, detail=detail,
                      versuch=str(next_attempt))
            row["status"] = "BANNED"
            return
        # INLINE-REPAIR: 1x Force-Reinstall
        write_log(PC_ID, "REPAIR", "INLINE_REPAIR_TRY", module=base_pkg, versuch=str(next_attempt))
        if install_package_isolated(pip_pkg, base_pkg, force_reinstall=True):
            try:
                mod = importlib.import_module(mod_name)
                write_log(PC_ID, "REPAIR", "INLINE_REPAIR_OK", module=base_pkg)
                write_log(PC_ID, "IMPORT", "IMPORT_OK", module=base_pkg)
                row["status"] = "OK"
                inject_into_scope(mod, entry, is_from_import)
                return
            except Exception as final_err:
                write_log(PC_ID, "REPAIR", "INLINE_REPAIR_FAIL", module=base_pkg,
                          detail=str(final_err), versuch=str(next_attempt))
        else:
            write_log(PC_ID, "REPAIR", "INLINE_REPAIR_FAIL", module=base_pkg, versuch=str(next_attempt))

        write_log(PC_ID, "INSTALL", "BANNED", module=base_pkg,
                  detail="Force-Reinstall fehlgeschlagen", versuch=str(next_attempt))
        row["status"] = "BANNED"
    for entry in import_list:
        process_entry(entry, is_from_import=False)
    for entry in from_list:
        process_entry(entry, is_from_import=True)


# EXECUTION
process_library_pipeline(LIBRARY_IMPORT, LIBRARY_FROM)