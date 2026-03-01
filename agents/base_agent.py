from abc import ABC, abstractmethod


class BaseAgent(ABC):

    @abstractmethod
    def analyze(self, lat, lon, state=None):
        pass