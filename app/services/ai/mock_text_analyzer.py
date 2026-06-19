import random
import time


class MockTextAnalyzer:
    sentiments = ("positive", "negative", "neutral")
    category_pool = (
        "business",
        "technology",
        "finance",
        "support",
        "legal",
        "product",
        "operations",
    )

    def analyze(self, content: str) -> dict[str, object]:
        time.sleep(random.uniform(1.0, 2.0))

        clean_content = " ".join(content.split())
        summary = clean_content[:180]
        if len(clean_content) > 180:
            summary = f"{summary}..."

        return {
            "sentiment": random.choice(self.sentiments),
            "confidence": round(random.uniform(0.55, 0.99), 4),
            "summary": summary,
            "categories": random.sample(self.category_pool, k=random.randint(2, 4)),
        }
