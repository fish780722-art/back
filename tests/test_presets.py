import unittest
from datetime import date

from streamlit.testing.v1 import AppTest

from presets import decode_settings, encode_settings, write_statement


class PresetTests(unittest.TestCase):
    def test_unconfigured_sync_has_visible_entry(self):
        app = AppTest.from_string(
            "import app\n"
            "app.load_symbol_search_results = lambda q: []\n"
            "app.main()"
        )
        app.run()
        self.assertFalse(app.exception)
        self.assertIn("參數方案", [item.label for item in app.sidebar.expander])
        self.assertTrue(any("尚未設定" in item.value for item in app.sidebar.info))

    def test_custom_dates_round_trip(self):
        settings = {"range_label": "自訂日期", "start_date": date(2025, 1, 1)}
        self.assertEqual(encode_settings(settings)["start_date"], "2025-01-01")
        self.assertEqual(decode_settings(encode_settings(settings)), settings)

    def test_overwrite_requires_owner_name_and_revision(self):
        sql, values = write_statement("google-user-a", "Swing", {"symbol": "SPY"}, 3)
        self.assertIn("where owner_id = %s and name = %s and revision = %s", sql.lower())
        self.assertEqual(values[-3:], ("google-user-a", "Swing", 3))

    def test_new_save_does_not_overwrite(self):
        sql, _ = write_statement("google-user-a", "Swing", {"symbol": "SPY"}, None)
        self.assertIn("on conflict (owner_id, name) do nothing", sql.lower())

    def test_loading_preserves_exact_symbol_after_rerun(self):
        app = AppTest.from_string(
            "import app\n"
            "app.load_symbol_search_results = lambda q: [{'symbol': 'SPCE', 'name': 'Other'}]\n"
            "app.main()"
        )
        app.session_state["preset_to_apply"] = {
            "symbol": "SPY",
            "range_label": "自訂日期",
            "start_date": date(2025, 1, 1),
            "end_date": date(2025, 12, 31),
            "short_window": 8,
            "long_window": 30,
            "use_stop_loss": True,
            "stop_loss": 8.0,
        }
        for _ in range(2):
            app.run()
            self.assertFalse(app.exception)
            self.assertEqual(app.selectbox(key="symbol_choice").value, "SPY")
            self.assertEqual(app.date_input(key="start_date").value, date(2025, 1, 1))
            self.assertEqual(app.number_input(key="short_window").value, 8)
            self.assertEqual(app.number_input(key="stop_loss").value, 8.0)
