import unittest

from parsers.llm_parser import LLMQueryParserV3


class ParserLogicTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = LLMQueryParserV3()

    def test_search_logic_requires_explicit_connectors(self) -> None:
        terms = ["ports", "shipwrecks", "mediterranean"]
        logic = self.parser._derive_search_logic(
            "ports or shipwrecks in Mediterranean Sea", terms
        )
        self.assertIsNotNone(logic)
        self.assertEqual("OR", logic.get("op"))

        implicit_logic = self.parser._derive_search_logic(
            "ports shipwrecks Mediterranean Sea", terms
        )
        self.assertIsNone(implicit_logic)

    def test_routing_biases_toward_location_keywords(self) -> None:
        table = self.parser._route_to_table("oil pipelines and powerplants in Nigeria")
        self.assertEqual("location", table)


if __name__ == "__main__":
    unittest.main()


