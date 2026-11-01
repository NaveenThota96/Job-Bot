"""Base portal adapter."""
from abc import ABC, abstractmethod

class PortalAdapter(ABC):
    name = "base"
    daily_cap = 25

    @abstractmethod
    def login(self, page, creds): ...

    @abstractmethod
    def search_jobs(self, page, criteria): ...

    @abstractmethod
    def apply(self, page, job, resume_path, profile): ...
