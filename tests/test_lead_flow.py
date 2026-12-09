import unittest
from unittest.mock import patch
from agent.graph import process_message, is_valid_email, detect_platform


class LeadFlowTests(unittest.TestCase):
    def test_platform_aliases_do_not_match_inside_words(self):
        for message in ("sign up", "invalid", "digital", "What is the refund policy?"):
            self.assertEqual(detect_platform(message), "")
        self.assertEqual(detect_platform("I use IG"), "Instagram")
        self.assertEqual(detect_platform("YouTube"), "YouTube")
        self.assertEqual(detect_platform("Tik Tok"), "TikTok")

    def test_email_validation(self):
        self.assertTrue(is_valid_email("alex@example.com"))
        for value in ("", "alex", "alex@", "alex@site", "a b@example.com"):
            self.assertFalse(is_valid_email(value))

    @patch("agent.graph.mock_lead_capture")
    @patch("agent.graph.retrieve_answer", return_value="Product information")
    def test_capture_requires_fields_and_is_not_repeated(self, retrieve, capture):
        capture.return_value = {"message": "Captured"}
        state = {}
        process_message(state, "sign up")
        self.assertEqual(state["lead_stage"], "awaiting_name")
        capture.assert_not_called()
        process_message(state, "Alex")
        self.assertEqual(state["lead_stage"], "awaiting_email")
        process_message(state, "invalid")
        self.assertEqual(state["lead_stage"], "awaiting_email")
        capture.assert_not_called()
        response = process_message(state, "What is the refund policy?")
        self.assertIn("Product information", response)
        self.assertEqual(state["lead_stage"], "awaiting_email")
        process_message(state, "alex@example.com")
        self.assertEqual(state["lead_stage"], "awaiting_platform")
        capture.assert_not_called()
        process_message(state, "YouTube")
        capture.assert_called_once_with("Alex", "alex@example.com", "YouTube")
        self.assertTrue(state["lead_captured"])
        process_message(state, "sign up")
        self.assertEqual(capture.call_count, 1)

    @patch("agent.graph.mock_lead_capture")
    def test_platform_known_early(self, capture):
        capture.return_value = {"message": "Captured"}
        state = {}
        process_message(state, "sign up for YouTube")
        process_message(state, "Alex")
        capture.assert_not_called()
        process_message(state, "alex@example.com")
        capture.assert_called_once_with("Alex", "alex@example.com", "YouTube")


if __name__ == "__main__":
    unittest.main()
