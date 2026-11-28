from creditrisk.adapters.strategies.credit_model import CreditModelStrategy, trained_model
from creditrisk.domain.ports import ModelStrategy


def build_strategy() -> ModelStrategy:
    return CreditModelStrategy(trained_model())
