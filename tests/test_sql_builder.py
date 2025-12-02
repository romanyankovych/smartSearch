import os
import unittest
from unittest import mock

from builders import sql_builder
from builders.sql_builder import SQLQueryBuilder, SQLiteAdapter, convert_positional_params


class SQLBuilderAdapterTests(unittest.TestCase):
    def test_convert_positional_params_renders_named_placeholders(self) -> None:
        query = "SELECT * FROM events WHERE countryCode = ? AND eventType = ?"
        rendered, params = convert_positional_params(query, ["US", "Conflict"])
        self.assertEqual(
            "SELECT * FROM events WHERE countryCode = :p0 AND eventType = :p1", rendered
        )
        self.assertEqual({"p0": "US", "p1": "Conflict"}, params)

    def test_default_adapter_is_sqlite(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            builder = SQLQueryBuilder(adapter=None, db_backend=None)
        self.assertIsInstance(builder.adapter, SQLiteAdapter)

    @mock.patch.object(sql_builder, "ClickHouseAdapter", autospec=True)
    def test_env_switches_to_clickhouse(self, mock_ch_adapter: mock.MagicMock) -> None:
        fake_adapter = mock.Mock()
        mock_ch_adapter.return_value = fake_adapter
        with mock.patch.dict(os.environ, {"DB_BACKEND": "clickhouse"}):
            builder = SQLQueryBuilder(adapter=None)
        mock_ch_adapter.assert_called_once()
        self.assertIs(builder.adapter, fake_adapter)


if __name__ == "__main__":
    unittest.main()

