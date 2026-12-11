# noise_filter_base.py
from abc import ABC, abstractmethod

class INoiseFilter(ABC):
    @abstractmethod
    def evaluate(self, point):
        pass
