"""Tool: text_stats - word/sentence/reading-time analysis of a block of text."""

import re


def register(mcp) -> str:

    @mcp.tool()
    def text_stats(text: str) -> dict:
        """Compute word count, sentence count, and estimated reading time for text."""
        words = re.findall(r"\b\w+\b", text)
        sentences = re.split(r"[.!?]+", text.strip())
        sentences = [s for s in sentences if s.strip()]
        word_count = len(words)
        reading_time_min = round(word_count / 200, 2)  # avg reading speed 200 wpm
        return {
            "word_count": word_count,
            "sentence_count": len(sentences),
            "avg_word_length": round(sum(len(w) for w in words) / max(word_count, 1), 2),
            "estimated_reading_time_minutes": reading_time_min,
        }

    return "text_stats"
