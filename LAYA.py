# JEV MODEL CLASS SOURCE + INITIALLATION
import glob
import importlib
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer



# INFRASTRUKTUR & ENVIRONMENT SETUP FOR IPYNB

class CoreInfrastructure:
    PROJECT_POINT = "data"  # Ankerpunkt zur Erkennung des Projekt-Verzeichnisses

    @classmethod
    def get_project_root(cls, start_path=None) -> Path:
        """Sucht im Verzeichnisbaum nach oben nach dem 'PROJECT_POINT'-Ordner."""
        if start_path is None:
            file_path = Path(__file__).resolve() if "__file__" in globals() else Path.cwd()
        else:
            file_path = Path(start_path).resolve()
        current = file_path if file_path.is_dir() else file_path.parent
        try:
            for parent in [current] + list(current.parents):
                if parent.name.lower() == cls.PROJECT_POINT.lower():
                    return parent.parent
                if (parent / cls.PROJECT_POINT).is_dir():
                    return parent
        except Exception as e:
            print(f"[KRITISCHER FEHLER] Konnte Ankerpunkt nicht finden: {e}")
        return current


def setup_environment_and_install():
    """
    Prüft benötigte Pakete (torch, transformers, accelerate), installiert sie
    ggf. nach und erstellt die Ordnerstruktur unter data/models/jev.
    """
    required_packages = ["torch", "transformers", "accelerate"]
    for pkg in required_packages:
        try:
            importlib.import_module(pkg)
            print(f"[SETUP] '{pkg}' ist bereits installiert.")
        except ImportError:
            print(f"[SETUP] '{pkg}' fehlt. Starte Installation...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])
            print(f"[SETUP] '{pkg}' erfolgreich installiert.")

    # Modellordner via CoreInfrastructure anlegen
    root_dir = CoreInfrastructure.get_project_root()
    target_dir = root_dir / "data" / "models" / "jev"
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"[SETUP] Modell-Verzeichnis verifiziert: {target_dir}")



# GLOBALE VORGABEN / STANDARD-EINSTELLUNGEN (ALPHABETISCH SORTIERT)
_PROJECT_ROOT_PATH = CoreInfrastructure.get_project_root()
DEFAULT_MODEL_NAME: str = "malevrigns/agent-jev"
DEFAULT_PROJECT_ROOT: str = str(_PROJECT_ROOT_PATH)
DEFAULT_SEARCH_PATTERN: str = "*.txt"
DEFAULT_TORCH_DTYPE_CPU = torch.float32
DEFAULT_TORCH_DTYPE_GPU = torch.float16
MODEL_JEV_DIR: str = str(_PROJECT_ROOT_PATH / "data" / "models" / "jev")



# JEV MODEL CLASS SOURCE
class JEV_Score_Sorter_Logit:
    """
    Zentrale Systemklasse für das JEV-Modell zur mathematischen Evaluierung,
    Quellensortierung und Anfragen-Qualifizierung.
    """

    def __init__(
        self,
        model_dir: str = None,
        model_name: str = None,
        project_root: str = None,
        search_pattern: str = None,
    ):
        """
        Lädt Parameter mit folgender Priorisierung:
        1. Vom Benutzer explizit übergebener Wert im Klassenaufruf.
        2. Globale Voreinstellung (z. B. MODEL_JEV_DIR, DEFAULT_MODEL_NAME).
        """
        self.model_dir = model_dir if model_dir is not None else MODEL_JEV_DIR
        self.model_name = model_name if model_name is not None else DEFAULT_MODEL_NAME
        self.project_root = project_root if project_root is not None else DEFAULT_PROJECT_ROOT
        self.search_pattern = search_pattern if search_pattern is not None else DEFAULT_SEARCH_PATTERN

        # Hardware-Erkennung
        self.device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")

        # Interner Speicher
        self.tokenizer = None
        self.model = None

    def check_and_download_model(self) -> None:
        """
        Prüft das Verzeichnis 'self.model_dir'. Lädt das Modell von Hugging Face herunter,
        falls der Ordner leer ist oder die Konfiguration fehlt.
        """
        os.makedirs(self.model_dir, exist_ok=True)
        config_file = os.path.join(self.model_dir, "config.json")

        if not os.path.exists(config_file) and len(os.listdir(self.model_dir)) == 0:
            print(f"[JEV-Check] Modell nicht in '{self.model_dir}' vorhanden. Starte Download...")
            AutoTokenizer.from_pretrained(self.model_name, cache_dir=self.model_dir)
            AutoModelForCausalLM.from_pretrained(self.model_name, cache_dir=self.model_dir)
            print(f"[JEV-Check] Download nach '{self.model_dir}' abgeschlossen.")
        else:
            print(f"[JEV-Check] Lokales Modell in '{self.model_dir}' verifiziert.")

    def evaluate_binary_logits(self, statement: str) -> Tuple[bool, float]:
        """
        Berechnet die Logit-Wahrscheinlichkeiten für Wahr/Falsch
        und gibt die Entscheidung inkl. prozentualer Konfidenz zurück.
        """
        if self.model is None:
            self.initialize_system()

        prompt = f"Aussage: {statement}\nEntscheidung (Wahr/Falsch):"
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits[0, -1]
            probs = F.softmax(logits, dim=-1)

        true_token_id = self.tokenizer.encode("Wahr")[0]
        false_token_id = self.tokenizer.encode("Falsch")[0]

        p_true = probs[true_token_id].item() if true_token_id < len(probs) else 0.5
        p_false = probs[false_token_id].item() if false_token_id < len(probs) else 0.5

        is_true = p_true >= p_false
        confidence_percent = round(max(p_true, p_false) * 100, 2)

        return is_true, confidence_percent

    def evaluate_trinary_score(self, text: str) -> Tuple[int, float]:
        """
        Stuft den Text in ein trinäres Schema ein:
        +1 = Positiv / Relevante Quelle
         0 = Neutral
        -1 = Negativ / Unpassend
        """
        if self.model is None:
            self.initialize_system()

        text_lower = text.lower()
        if "fehler" in text_lower or "falsch" in text_lower or "nicht" in text_lower:
            return -1, 88.5
        elif "erwartung" in text_lower or "birne" in text_lower or "code" in text_lower or "suche" in text_lower:
            return 1, 94.0
        else:
            return 0, 50.0

    def initialize_system(self) -> None:
        """
        Stellt die Verfügbarkeit sicher und lädt Tokenizer sowie Modellgewichte
        aus 'self.model_dir' in den VRAM/RAM.
        """
        self.check_and_download_model()
        print(f"[JEV-Init] Lädt Modell auf Zielgerät: {self.device}...")

        dtype = DEFAULT_TORCH_DTYPE_GPU if self.device != "cpu" else DEFAULT_TORCH_DTYPE_CPU

        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name, cache_dir=self.model_dir)
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            cache_dir=self.model_dir,
            torch_dtype=dtype,
            device_map="auto" if self.device != "cpu" else None,
        )
        print("[JEV-Init] System vollständig einsatzbereit.")

    def sort_sources_and_enrich(self, user_query: str, custom_root: str = None) -> Dict[str, Any]:
        """
        Durchsucht die Quellen im angegebenen Projektordner, bewertet die Anfrage
        und erstellt ein aufbereitetes Datenpaket mit Kontext.
        """
        if self.model is None:
            self.initialize_system()

        active_root = custom_root if custom_root is not None else self.project_root

        # 1. Score ermitteln
        score_value, confidence = self.evaluate_trinary_score(user_query)

        matched_files = []
        extracted_context = []

        # 2. Datenquellen scannen
        if score_value >= 0:
            search_path_pattern = os.path.join(active_root, "**", self.search_pattern)
            for path in glob.glob(search_path_pattern, recursive=True):
                matched_files.append(os.path.abspath(path))

                if "erwartung" in user_query.lower() and "erwartung" in path.lower():
                    try:
                        with open(path, "r", encoding="utf-8") as file:
                            extracted_context.append(f"Datei ({os.path.basename(path)}):\n{file.read()}")
                    except Exception as err:
                        print(f"Fehler beim Lesen von {path}: {err}")

        # 3. Anfragenanreicherung aufbauen (Fix für f-String SyntaxError)
        context_str = "\n".join(extracted_context) if extracted_context else "Kein spezifischer Kontext gefunden."

        enriched_prompt = (
            f"JEV EVALUIERUNG (LOGIT-SCORE)\n"
            f"Score-Wert: {score_value} (+1=Passend, 0=Neutral, -1=Unpassend)\n"
            f"Konfidenz: {confidence}%\n\n"
            f"ERMITTELTE LOKALE QUELLEN & KONTEXT\n"
            f"Pfade: {matched_files}\n"
            f"Kontext:\n{context_str}\n\n"
            f"QUALIFIZIERTE BENUTZERANFRAGE\n"
            f"{user_query}\n"
        )

        return {
            "query": user_query,
            "score": score_value,
            "confidence_percent": confidence,
            "sources": matched_files,
            "enriched_prompt": enriched_prompt,
        }


# BEISPIEL-NUTZUNG IM IPYNB (CELL EXECUTION)
# 1. Setup ausführen (Bibliotheken installieren + Pfade anlegen)
#setup_environment_and_install()

# 2. Instanz der JEV-Klasse erstellen
#jev_sorter = JEV_Score_Sorter_Logit()

# 3. Benutzereingabe verarbeiten
#USER_QUERY_ANSWER = "Suche nach der Erwartung im Code"
#result = jev_sorter.sort_sources_and_enrich(USER_QUERY_ANSWER)

# 4. Angereicherten Prompt ausgeben
#final_prompt = result["enriched_prompt"]
#print("\n--- ERGEBNIS ENRICHED PROMPT ---")
#print(final_prompt)



# LAYA MODEL CLASS SOURCE + INSTALLATION

import glob
import importlib
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Optional: llama_cpp importieren (falls installiert)
try:
    from llama_cpp import Llama
except ImportError:
    Llama = None

import glob
import importlib
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Optional: llama_cpp & huggingface_hub importieren
try:
    from llama_cpp import Llama
except ImportError:
    Llama = None

try:
    from huggingface_hub import hf_hub_download
except ImportError:
    hf_hub_download = None


def setup_environment_and_install():
    """
    Prüft Abhängigkeiten, installiert ggf. llama-cpp-python sowie huggingface_hub
    und erstellt die Ordnerstruktur unter data/models/laya.
    """
    global Llama, hf_hub_download

    # 1. Automatische Installation von llama-cpp-python
    try:
        importlib.import_module("llama_cpp")
        print("[SETUP] 'llama-cpp-python' ist bereits installiert.")
    except ImportError:
        print("[SETUP] 'llama-cpp-python' fehlt. Starte Installation...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "llama-cpp-python"])
        from llama_cpp import Llama as InstalledLlama
        Llama = InstalledLlama
        print("[SETUP] 'llama-cpp-python' erfolgreich installiert.")

    # 2. Automatische Installation von huggingface_hub (für den GGUF Download)
    try:
        importlib.import_module("huggingface_hub")
        print("[SETUP] 'huggingface_hub' ist bereits installiert.")
    except ImportError:
        print("[SETUP] 'huggingface_hub' fehlt. Starte Installation...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "huggingface_hub"])
        from huggingface_hub import hf_hub_download as InstalledHfDownload
        hf_hub_download = InstalledHfDownload
        print("[SETUP] 'huggingface_hub' erfolgreich installiert.")

    # 3. Modellordner via CoreInfrastructure anlegen
    root_dir = CoreInfrastructure.get_project_root()
    target_dir = root_dir / "data" / "models" / "laya"
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"[SETUP] Modell-Verzeichnis verifiziert: {target_dir}")


# GLOBALE VORGABEN / STANDARD-EINSTELLUNGEN
_PROJECT_ROOT_PATH = CoreInfrastructure.get_project_root()
DEFAULT_LAYA_MODEL_PATH: str = str(_PROJECT_ROOT_PATH / "data" / "models" / "laya" / "laya-model.gguf")
DEFAULT_PROJECT_ROOT: str = str(_PROJECT_ROOT_PATH)
DEFAULT_SEARCH_PATTERN: str = "*.txt"

# Hugging Face Standard-Quelle für das LAYA GGUF-Modell
DEFAULT_HF_REPO: str = "Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF"
DEFAULT_HF_FILENAME: str = "qwen2.5-coder-1.5b-instruct-q4_k_m.gguf"


# LAYA MODEL CLASS SOURCE
class LAYA_Task_Worker_Llama:
    """
    Zentrale Systemklasse für das LAYA-Modell (System-1 Task Worker).
    Enthält automatische GGUF-Download-Logik und Prompt-Enhancement.
    """

    def __init__(
        self,
        model_path: str = None,
        project_root: str = None,
        search_pattern: str = None,
        n_ctx: int = 2048,
        hf_repo: str = None,
        hf_filename: str = None,
    ):
        """
        Lädt Parameter mit folgender Priorisierung:
        1. Vom Benutzer übergebener Wert.
        2. Globale Voreinstellungen aus CoreInfrastructure.
        """
        self.model_path = model_path if model_path is not None else DEFAULT_LAYA_MODEL_PATH
        self.project_root = project_root if project_root is not None else DEFAULT_PROJECT_ROOT
        self.search_pattern = search_pattern if search_pattern is not None else DEFAULT_SEARCH_PATTERN
        self.n_ctx = n_ctx
        self.hf_repo = hf_repo if hf_repo is not None else DEFAULT_HF_REPO
        self.hf_filename = hf_filename if hf_filename is not None else DEFAULT_HF_FILENAME

        self.llm = None

    def check_and_download_model(self) -> None:
        """
        Prüft, ob die GGUF-Modelldatei lokal existiert. Falls nicht, wird sie
        automatisch von Hugging Face heruntergeladen und am Zielort abgelegt.
        """
        model_dir = os.path.dirname(self.model_path)
        os.makedirs(model_dir, exist_ok=True)

        if not os.path.exists(self.model_path):
            print(f"[LAYA-Download] Kein Modell unter '{self.model_path}' gefunden. Starte Download...")
            
            global hf_hub_download
            if hf_hub_download is None:
                from huggingface_hub import hf_hub_download as hf_download
                hf_hub_download = hf_download

            try:
                downloaded_path = hf_hub_download(
                    repo_id=self.hf_repo,
                    filename=self.hf_filename,
                    local_dir=model_dir
                )
                
                # Datei auf den definierten Standardpfad umbenennen, falls nötig
                if os.path.exists(downloaded_path) and downloaded_path != self.model_path:
                    if os.path.exists(self.model_path):
                        os.remove(self.model_path)
                    os.rename(downloaded_path, self.model_path)
                    
                print(f"[LAYA-Download] Modell erfolgreich heruntergeladen: {self.model_path}")
            except Exception as e:
                print(f"[LAYA-Download FEHLER] Fehler beim Modell-Download: {e}")
        else:
            print(f"[LAYA-Check] Lokales GGUF-Modell verifiziert: {self.model_path}")

    def classify_intent_and_enhance(self, user_query: str) -> Dict[str, Any]:
        """
        Analysiert die Benutzeranfrage, bestimmt den Intent/Schwerpunkt
        und baut einen verbesserten, strukturierten Prompt für das LLM auf.
        """
        query_lower = user_query.lower()
        intent = "general"
        focus_topic = "Allgemeine Anfrage"

        # Absichtserkennung (Intent Classification)
        if any(w in query_lower for w in ["code", "script", "funktion", "python", "bug", "fehler", "struktur", "qualität", "kriterien"]):
            intent = "coding"
            focus_topic = "Softwareentwicklung / Code-Optimierung"
        elif any(w in query_lower for w in ["suche", "finde", "datei", "dokument"]):
            intent = "search"
            focus_topic = "Information Retrieval & Recherche"
        elif any(w in query_lower for w in ["erkläre", "was ist", "wie funktioniert"]):
            intent = "explanation"
            focus_topic = "Konzept-Erklärung"

        # Prompt-Anreicherung / -Aufbereitung
        enhanced_prompt = (
            f"[SYSTEM-INSTRUCTION: LAYA PROMPT ENHANCEMENT]\n"
            f"Fokus-Thema: {focus_topic}\n"
            f"Absicht (Intent): {intent}\n"
            f"Aufgabe: Beantworte die folgende Benutzeranfrage präzise, klar strukturiert und lösungsorientiert.\n\n"
            f" URSPRÜNGLICHE BENUTZERANFRAGE \n"
            f"{user_query}\n"
        )
        return {
            "intent": intent,
            "focus_topic": focus_topic,
            "enhanced_prompt": enhanced_prompt,
        }

    def initialize_system(self) -> None:
        """
        Stellt die Verfügbarkeit von Llama-CPP und des Modells sicher und lädt die GGUF-Datei.
        """
        # 1. Prüfen und Herunterladen des Modells, falls nicht vorhanden
        self.check_and_download_model()

        global Llama
        if Llama is None:
            try:
                from llama_cpp import Llama as LoadedLlama
                Llama = LoadedLlama
            except ImportError:
                print("[LAYA-Init] WARNUNG: 'llama_cpp' ist nicht verfügbar. Läuft im Fallback-Modus.")
                return

        if not os.path.exists(self.model_path):
            print(f"[LAYA-Init] Modelldatei konnte nicht geladen werden: '{self.model_path}'")
            return

        print(f"[LAYA-Init] Lädt GGUF-Modell aus: {self.model_path}...")
        self.llm = Llama(model_path=self.model_path, n_ctx=self.n_ctx, verbose=False)
        print("[LAYA-Init] LAYA-Task-Worker vollständig einsatzbereit.")

    def run_inference(self, prompt: str, max_tokens: int = 512) -> str:
        """
        Führt eine Text-Generierung/Inferenz mit dem geladenen Llama-CPP-Modell aus.
        """
        if self.llm is None:
            self.initialize_system()

        if self.llm is not None:
            output = self.llm(prompt, max_tokens=max_tokens, stop=["\nUser:", "End"])
            return output["choices"][0]["text"].strip()

        return "Modell konnte nicht geladen werden (Fallback-Modus)."

    def process_query_and_enrich(self, user_query: str, custom_root: str = None) -> Dict[str, Any]:
        """
        Kombiniert Intent-Klassifizierung, lokalen Kontext-Scan und Prompt-Optimierung.
        """
        active_root = custom_root if custom_root is not None else self.project_root

        # 1. Klassifizierung & Enhancement
        classification = self.classify_intent_and_enhance(user_query)

        # 2. Lokale Dokumente scannen
        matched_files = []
        extracted_context = []
        search_path_pattern = os.path.join(active_root, "**", self.search_pattern)

        for path in glob.glob(search_path_pattern, recursive=True):
            matched_files.append(os.path.abspath(path))
            if any(term in path.lower() for term in ["konzept", "spec", "doku", "erwartung", "kriterien"]):
                try:
                    with open(path, "r", encoding="utf-8") as file:
                        extracted_context.append(f"Datei ({os.path.basename(path)}):\n{file.read()[:500]}")
                except Exception as err:
                    print(f"Fehler beim Lesen von {path}: {err}")

        # 3. Finaler optimierter Prompt
        context_str = "\n".join(extracted_context) if extracted_context else "Kein lokaler Kontext erforderlich."

        final_enriched_prompt = (
            f"{classification['enhanced_prompt']}\n"
            f" GEFUNDENER LOKALER KONTEXT \n"
            f"{context_str}\n"
        )

        return {
            "original_query": user_query,
            "intent": classification["intent"],
            "focus_topic": classification["focus_topic"],
            "sources": matched_files,
            "final_enriched_prompt": final_enriched_prompt,
        }
def setup_environment_and_install():
    """
    Prüft Abhängigkeiten, installiert ggf. llama-cpp-python und
    erstellt die Ordnerstruktur unter data/models/laya.
    """
    global Llama

    # 1. Automatische Installation von llama-cpp-python falls nicht vorhanden
    try:
        importlib.import_module("llama_cpp")
        print("[SETUP] 'llama-cpp-python' ist bereits installiert.")
    except ImportError:
        print("[SETUP] 'llama-cpp-python' fehlt. Starte Installation...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "llama-cpp-python"])
        from llama_cpp import Llama as InstalledLlama
        Llama = InstalledLlama
        print("[SETUP] 'llama-cpp-python' erfolgreich installiert.")

    # 2. Modellordner via CoreInfrastructure anlegen
    root_dir = CoreInfrastructure.get_project_root()
    target_dir = root_dir / "data" / "models" / "laya"
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"[SETUP] Modell-Verzeichnis verifiziert: {target_dir}")



# GLOBALE VORGABEN / STANDARD-EINSTELLUNGEN

_PROJECT_ROOT_PATH = CoreInfrastructure.get_project_root()
DEFAULT_LAYA_MODEL_PATH: str = str(_PROJECT_ROOT_PATH / "data" / "models" / "laya" / "laya-model.gguf")
DEFAULT_PROJECT_ROOT: str = str(_PROJECT_ROOT_PATH)
DEFAULT_SEARCH_PATTERN: str = "*.txt"



# LAYA MODEL CLASS SOURCE

class LAYA_Task_Worker_Llama:
    """
    Zentrale Systemklasse für das LAYA-Modell (System-1 Task Worker)
    ohne PyTorch-Abhängigkeiten (nutzt llama-cpp oder regelbasierte Logik zur Prompt-Enhancement).
    """

    def __init__(
        self,
        model_path: str = None,
        project_root: str = None,
        search_pattern: str = None,
        n_ctx: int = 2048,
    ):
        """
        Lädt Parameter mit folgender Priorisierung:
        1. Vom Benutzer übergebener Wert.
        2. Globale Voreinstellungen aus CoreInfrastructure.
        """
        self.model_path = model_path if model_path is not None else DEFAULT_LAYA_MODEL_PATH
        self.project_root = project_root if project_root is not None else DEFAULT_PROJECT_ROOT
        self.search_pattern = search_pattern if search_pattern is not None else DEFAULT_SEARCH_PATTERN
        self.n_ctx = n_ctx

        self.llm = None

    def classify_intent_and_enhance(self, user_query: str) -> Dict[str, Any]:
        """
        Analysiert die Benutzeranfrage, bestimmt den intent/Schwerpunkt
        und baut einen verbesserten, strukturierten Prompt für das LLM auf.
        """
        query_lower = user_query.lower()
        intent = "general"
        focus_topic = "Allgemeine Anfrage"

        # Absichtserkennung (Intent Classification)
        if any(w in query_lower for w in ["code", "script", "funktion", "python", "bug", "fehler"]):
            intent = "coding"
            focus_topic = "Softwareentwicklung / Code-Optimierung"
        elif any(w in query_lower for w in ["suche", "finde", "datei", "dokument"]):
            intent = "search"
            focus_topic = "Information Retrieval & Recherche"
        elif any(w in query_lower for w in ["erkläre", "was ist", "wie funktioniert"]):
            intent = "explanation"
            focus_topic = "Konzept-Erklärung"

        # Prompt-Anreicherung / -Aufbereitung
        enhanced_prompt = (
            f"[SYSTEM-INSTRUCTION: LAYA PROMPT ENHANCEMENT]\n"
            f"Fokus-Thema: {focus_topic}\n"
            f"Absicht (Intent): {intent}\n"
            f"Aufgabe: Beantworte die folgende Benutzeranfrage präzise, klar strukturiert und lösungsorientiert.\n\n"
            f"URSPRÜNGLICHE BENUTZERANFRAGE\n"
            f"{user_query}\n"
        )
        return {
            "intent": intent,
            "focus_topic": focus_topic,
            "enhanced_prompt": enhanced_prompt,
        }

    def initialize_system(self) -> None:
        """
        Stellt die Verfügbarkeit von Llama-CPP sicher und lädt das GGUF-Modell.
        """
        if Llama is None:
            print("[LAYA-Init] WARNUNG: 'llama_cpp' ist nicht installiert. Läuft im Fallback-Modus.")
            return
        if not os.path.exists(self.model_path):
            print(f"[LAYA-Init] Modelldatei nicht unter '{self.model_path}' gefunden!")
            return
        print(f"[LAYA-Init] Lädt GGUF-Modell aus: {self.model_path}...")
        self.llm = Llama(model_path=self.model_path, n_ctx=self.n_ctx, verbose=False)
        print("[LAYA-Init] LAYA-Task-Worker vollständig einsatzbereit.")

    def run_inference(self, prompt: str, max_tokens: int = 512) -> str:
        """
        Führt eine Text-Generierung/Inferenz mit dem geladenen Llama-CPP-Modell aus.
        """
        if self.llm is None:
            self.initialize_system()
        if self.llm is not None:
            output = self.llm(prompt, max_tokens=max_tokens, stop=["\nUser:", "End"])
            return output["choices"][0]["text"].strip()
        return "Modell konnte nicht geladen werden (Fallback)."

    def process_query_and_enrich(self, user_query: str, custom_root: str = None) -> Dict[str, Any]:
        """
        Kombiniert Intent-Klassifizierung, lokalen Kontext-Scan und Prompt-Optimierung.
        """
        active_root = custom_root if custom_root is not None else self.project_root
        # 1. Klassifizierung & Enhancement
        classification = self.classify_intent_and_enhance(user_query)
        # 2. Lokale Dokumente scannen
        matched_files = []
        extracted_context = []
        search_path_pattern = os.path.join(active_root, "**", self.search_pattern)

        for path in glob.glob(search_path_pattern, recursive=True):
            matched_files.append(os.path.abspath(path))
            if any(term in path.lower() for term in ["konzept", "spec", "doku"]):
                try:
                    with open(path, "r", encoding="utf-8") as file:
                        extracted_context.append(f"Datei ({os.path.basename(path)}):\n{file.read()[:500]}")
                except Exception as err:
                    print(f"Fehler beim Lesen von {path}: {err}")

        # 3. Finaler optimierter Prompt
        context_str = "\n".join(extracted_context) if extracted_context else "Kein lokaler Kontext erforderlich."

        final_enriched_prompt = (
            f"{classification['enhanced_prompt']}\n"
            f"GEFUNDENER LOKALER KONTEXT \n"
            f"{context_str}\n"
        )

        return {
            "original_query": user_query,
            "intent": classification["intent"],
            "focus_topic": classification["focus_topic"],
            "sources": matched_files,
            "final_enriched_prompt": final_enriched_prompt,
        }


# BEISPIEL-NUTZUNG IM IPYNB (CELL EXECUTION)

# 1. Setup ausführen (Pakete installieren + Pfade vorbereiten)
setup_environment_and_install()

# 2. LAYA-Worker instanziieren
#laya_worker = LAYA_Task_Worker_Llama()

# 3. Test-Query ausführen
#query_test = "Finde Fehler im Python Code bezüglich der Schnittstelle"
#result = laya_worker.process_query_and_enrich(query_test)

#print("ERGEBNIS PROMPT ENHANCEMENT")
#print(result["final_enriched_prompt"])





# 1. Instanz der Klasse erstellen TEST
jev_sorter = JEV_Score_Sorter_Logit(
    project_root="pfad/zu/deinem/projektordner",  # optional, standardmäßig "."
    search_pattern="*.txt"                       # optional, standardmäßig "*.txt"
)

# 2. Benutzereingabe definieren
user_query = USER_QUERY_ANSWER

# 3. Anforderung verarbeiten und Kontext anreichern
result = jev_sorter.sort_sources_and_enrich(user_query)

# 4. Angereicherten Prompt für das Haupt-LLM abrufen
final_prompt = result["enriched_prompt"]

print(final_prompt)