import unittest

from pipeline import agent, io, tools


def row(**changes):
    base = {"order_id": "1", "order_date": "2026-01-05", "customer": "A",
            "region": "South", "amount": "10.0"}
    return {**base, **changes}


class PipelineTests(unittest.TestCase):
    def test_parsers(self):
        self.assertEqual(tools.parse_date("05/01/2026"), "2026-01-05")
        self.assertIsNone(tools.parse_date("2026-13-40"))
        self.assertEqual(tools.parse_amount("2,450.00"), 2450.0)
        self.assertIsNone(tools.parse_amount("nan"))

    def test_clean_data_needs_no_steps(self):
        self.assertEqual(agent.run([row()])[2]["steps"], [])

    def test_agent_converges_on_sample(self):
        clean, bad, result = agent.run(io.extract("data/sales.csv"))
        self.assertEqual(result["remaining_issues"], {})
        self.assertEqual((len(clean), len(bad)), (5, 5))


if __name__ == "__main__":
    unittest.main()
