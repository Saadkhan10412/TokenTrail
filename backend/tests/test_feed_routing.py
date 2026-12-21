import unittest
from types import SimpleNamespace

from app.automation.feeds import classify_entry


class FeedRoutingTests(unittest.TestCase):
    def classify(self, source_name, title, summary=""):
        source = SimpleNamespace(name=source_name)
        entry = {"title": title, "summary": summary}
        return classify_entry(source, entry)

    def test_machine_unlearning_is_research(self):
        category = self.classify(
            "Arxiv",
            "Machine unlearning for large language models",
            "A new experiment and benchmark.",
        )
        self.assertEqual(category, "Research")

    def test_anthropic_funding_is_industry(self):
        category = self.classify(
            "AI Industry",
            "Anthropic raises a new funding round",
        )
        self.assertEqual(category, "AI Industry")

    def test_model_release_is_latest_releases(self):
        category = self.classify(
            "Hugging Face Blog",
            "New model release: Example-3",
        )
        self.assertEqual(category, "Latest Releases")

    def test_sdk_update_is_developer_update(self):
        category = self.classify(
            "Developer News",
            "New SDK and API for AI agents",
        )
        self.assertEqual(category, "Developer Updates")


if __name__ == "__main__":
    unittest.main()
