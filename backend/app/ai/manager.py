"""Composite suggestion manager with fallback handling."""

from app.ai.heuristic import HeuristicProvider
from app.ai.ollama import OllamaProvider
from app.ai.provider import ProposedMapping, SuggestionProvider
from app.core.config import settings


class SuggestionManager:
    """Manages suggestion providers, routing and graceful fallbacks."""

    def __init__(self) -> None:
        self.heuristic = HeuristicProvider()
        self.ollama = OllamaProvider()

    def get_provider(self, name: str | None = None) -> SuggestionProvider:
        """Resolve requested provider or fall back safely."""
        target = (name or settings.AI_PROVIDER).lower()

        if target == "ollama":
            if self.ollama.is_available():
                return self.ollama
            # Graceful fallback to heuristic if Ollama is unreachable
            return self.heuristic

        return self.heuristic

    def suggest(
        self,
        raw_line: str,
        tokens: list[str],
        context: list[str],
        vendor: str,
        preferred_provider: str | None = None,
    ) -> ProposedMapping | None:
        """Generate a suggestion using the designated provider, falling back as needed."""
        provider = self.get_provider(preferred_provider)
        suggestion = provider.generate_suggestion(
            raw_line=raw_line,
            tokens=tokens,
            context=context,
            vendor=vendor,
        )

        # If primary provider (e.g. Ollama) failed to return a suggestion, fall back to heuristic
        if suggestion is None and provider.name != "heuristic":
            suggestion = self.heuristic.generate_suggestion(
                raw_line=raw_line,
                tokens=tokens,
                context=context,
                vendor=vendor,
            )

        return suggestion


# Global singleton instance
default_suggestion_manager = SuggestionManager()
