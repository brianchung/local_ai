from abc import ABC, abstractmethod

class BaseEngine(ABC):
    @abstractmethod
    def list_models(self): ...
    @abstractmethod
    def generate(self, model, messages, stream=False, on_chunk=None): ...
    def health_check(self):
        return bool(self.list_models())
