import unittest

from think_with_mcps.consensus import choose_consensus
from think_with_mcps.web import SearchResult


class ConsensusTests(unittest.TestCase):
    def test_choose_consensus_prefers_most_common_snippet(self) -> None:
        results = [
            SearchResult(title="a", snippet="Python is popular", url="https://one.example"),
            SearchResult(title="b", snippet="Python is popular", url="https://two.example"),
            SearchResult(title="c", snippet="Rust is fast", url="https://three.example"),
        ]

        answer = choose_consensus(results)

        self.assertEqual(answer.answer, "Python is popular")
        self.assertEqual(answer.confidence, 0.67)
        self.assertEqual(len(answer.supporting_sources), 2)


if __name__ == "__main__":
    unittest.main()
