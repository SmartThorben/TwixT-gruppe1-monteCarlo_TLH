from abc import ABC, abstractmethod

class TwixtBoardObserver(ABC):
    """
    Interface for model board observers
    """
    @abstractmethod
    def update(self) -> None:
        """Update the board observer from the model"""
        pass