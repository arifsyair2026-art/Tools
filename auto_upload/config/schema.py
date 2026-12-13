import os
import yaml
from dotenv import load_dotenv

# Paksa Python baca .env dari root folder (satu level di atas folder config)
env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
# Tambahkan override=True
load_dotenv(env_path, override=True) 

from typing import Dict, Optional, List
from pydantic import BaseModel, Field, ValidationError

class TargetConfig(BaseModel):
    """Model konfigurasi untuk satu target website."""
    name: str
    base_url: str
    login_url: str
    upload_url: Optional[str] = None  # Boleh kosong, nanti s4 yang cari
    
    username: str
    password_env: str  # Nama env var, misal: "DVWA_PASSWORD"
    
    role: str = "admin"  # Default role
    
    # Header kustom (User-Agent, Referer, dll)
    headers: Dict[str, str] = Field(default_factory=dict)
    
    # Proxy opsional (berguna kalau mau intip request di Burp Suite)
    proxy: Optional[str] = None

    @property
    def password(self) -> str:
        """Mengambil password dari environment variable (.env)."""
        pwd = os.getenv(self.password_env)
        if not pwd:
            raise ValueError(
                f"❌ Password untuk target '{self.name}' gagal dimuat. "
                f"Pastikan environment variable '{self.password_env}' ada di file .env"
            )
        print(f"      [DEBUG ENV] Membaca {self.password_env} = '{pwd.strip()}'")
        return pwd.strip()

class AppConfig(BaseModel):
    """Root model untuk menampung semua target."""
    targets: Dict[str, TargetConfig]

def load_config(filepath: str = "config/sites.yaml") -> AppConfig:
    """Membaca file YAML dan memvalidasinya dengan Pydantic."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File config tidak ditemukan: {filepath}")
        
    with open(filepath, "r", encoding="utf-8") as f:
        try:
            raw_data = yaml.safe_load(f)
            return AppConfig(**raw_data)
        except yaml.YAMLError as e:
            raise ValueError(f"Format YAML tidak valid: {e}")
        except ValidationError as e:
            raise ValueError(f"Struktur config di {filepath} salah:\n{e}")