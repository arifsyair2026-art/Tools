# core/stage.py
from abc import ABC, abstractmethod
from core.context import ScanContext

class BaseStage(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Nama tahap (untuk logging)."""
        pass

    def can_run(self, ctx: ScanContext) -> bool:
        """
        Syarat boleh jalan atau nggak.
        Default: Jalan selama pipeline belum di-abort.
        """
        return not ctx.aborted

    @abstractmethod
    def run(self, ctx: ScanContext) -> None:
        """Logika utama tahap."""
        pass