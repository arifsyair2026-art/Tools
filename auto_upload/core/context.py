# core/context.py
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
import httpx
from config.schema import TargetConfig

@dataclass
class ScanContext:
    target: TargetConfig
    client: httpx.Client
    local_file_path: Optional[str] = None
    
    # State antar tahap
    cookies: Dict[str, str] = field(default_factory=dict)
    phpinfo: Dict[str, Any] = field(default_factory=dict)
    allowed_actions: List[str] = field(default_factory=list)
    upload_forms: List[Dict[str, Any]] = field(default_factory=list)
    usable_forms: List[Dict[str, Any]] = field(default_factory=list)  # P8-4: semua form yang bisa menulis

    active_form: Optional[Dict[str, Any]] = None
    panel_url: Optional[str] = None # P4-1: Simpan URL setelah login
    crawl_pages: List[str] = field(default_factory=list)

    # Hasil Gate (G-A, G-B, G-C)
    gates: Dict[str, bool] = field(default_factory=dict) 
    
    # Log percobaan
    attempts: List[Dict[str, Any]] = field(default_factory=list)
    evidence: List[str] = field(default_factory=list)
    http_statuses: List[int] = field(default_factory=list)
    blocked_streak: int = 0
    persist_mode: bool = False
    via_shell: bool = False        # P8-3: tulis loader/engine lewat channel yang sudah RCE
    htaccess_mode: bool = False    # P8-2: izinkan percobaan .htaccess
    
    # Kesimpulan
    verdict: str = "INCONCLUSIVE"
    aborted: bool = False  # Kalau True, pipeline berhenti (misal kena IP ban / gate gagal)
    is_authenticated: bool = False