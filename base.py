from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    def __init__(self, provider_name: str) -> None:
        self._provider_name = provider_name

    @property
    def provider_name(self) -> str:
        return self._provider_name

    @abstractmethod
    def process_payment(self, amount: float) -> bool:
        raise NotImplementedError

    @abstractmethod
    def describe(self) -> str:
        raise NotImplementedError
