import unittest
from unittest.mock import patch

from app import create_app
from services.campus_service import process_request

base_request = {"user_name": "Ali", "user_role": "Student"}
extra_fields = {
    "source": "Hostel",
    "destination": "Library",
    "route_mode": "A*",
    "course": "AI",
    "group": "G1",
    "severity": 3,
    "time_sensitivity": 3,
    "crowd_level": 3,
    "distance": 5,
}
expected_stages = {
    "Navigation_Only": ["Input", "Router", "Search", "Response"],
    "Eligibility_Check": ["Input", "Router", "Logic", "Response"],
    "Booking_or_Scheduling": ["Input", "Router", "Logic", "CSP", "Response"],
    "Urgent_Service_Request": ["Input", "Router", "ANN", "Logic", "Response"],
    "Full_Service_Request": ["Input", "Router", "ANN", "Logic", "CSP", "Search", "Response"],
}


def make_request(request_type):
    """Builds a full valid request for a type."""
    return {**base_request, **extra_fields, "request_type": request_type}


class PipelineTests(unittest.TestCase):
    def test_each_request_type_uses_its_pipeline(self):
        """Checks the stages that run for every request type."""
        for request_type, stages in expected_stages.items():
            response = process_request(make_request(request_type))
            self.assertEqual(response["status"], "approved", request_type)
            self.assertEqual(response["stages"], stages, request_type)

    def test_logic_rejection_stops_the_pipeline(self):
        """Checks that nothing runs after logic rejects."""
        rejection = {"allowed": False, "reason": "Not allowed", "proof": []}
        with patch("services.campus_service.check_request", return_value=rejection):
            response = process_request(make_request("Full_Service_Request"))
        self.assertEqual(response["status"], "rejected")
        self.assertEqual(response["stages"], ["Input", "Router", "ANN", "Logic", "Response"])

    def test_module_error_gives_failed_status(self):
        """Checks that an error from a module gives a failed answer."""
        error = {"status": "error", "message": "No route found"}
        with patch("services.campus_service.find_route", return_value=error):
            response = process_request(make_request("Navigation_Only"))
        self.assertEqual(response["status"], "failed")

    def test_bad_input_gives_invalid_status(self):
        """Checks that bad input never crashes."""
        bad_requests = [
            None,
            "text",
            {},
            {**make_request("Navigation_Only"), "source": "Moon"},
            {**make_request("Urgent_Service_Request"), "severity": 9},
            {**make_request("Booking_or_Scheduling"), "group": "G9"},
            {**make_request("Cooking")},
        ]
        for bad_request in bad_requests:
            self.assertEqual(process_request(bad_request)["status"], "invalid", bad_request)


class RegressionTests(unittest.TestCase):
    def test_logic_error_stops_without_crashing(self):
        """Return failed when Logic reports an error and skip downstream modules."""
        error = {"status": "error", "message": "KB unavailable"}
        with patch("services.campus_service.check_request", return_value=error), \
             patch("services.campus_service.schedule_request") as scheduler:
            result = process_request(make_request("Full_Service_Request"))
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["stages"], ["Input", "Router", "ANN", "Logic", "Response"])
        scheduler.assert_not_called()

    def test_invalid_numeric_values(self):
        """Reject nonfinite numbers, booleans, and missing active numeric fields."""
        for value in ("NaN", float("inf"), True, None, -1):
            request = {**make_request("Urgent_Service_Request"), "severity": value}
            self.assertEqual(process_request(request)["status"], "invalid")

    def test_module_guards(self):
        """Verify that public module entry points safely reject bad inputs."""
        from modules.ann.priority_module import predict_priority
        from modules.csp.csp_scheduler import schedule_request
        from modules.logic.logic_module import check_request
        from modules.search.route_finder import find_route
        for function in (predict_priority, schedule_request, check_request):
            for value in (None, {}, []):
                self.assertEqual(function(value)["status"], "error")
        self.assertEqual(find_route("Moon", "Library", True, True)["status"], "error")
        self.assertEqual(find_route([], "Library", True, True)["status"], "error")

    def test_exceptions_and_malformed_results(self):
        """Stop cleanly when a module raises or returns a malformed result."""
        with patch("services.campus_service.predict_priority", side_effect=ValueError):
            self.assertEqual(process_request(make_request("Full_Service_Request"))["status"], "failed")
        for value in (None, {}, {"allowed": "yes", "reason": "", "proof": []}):
            with patch("services.campus_service.check_request", return_value=value):
                self.assertEqual(process_request(make_request("Eligibility_Check"))["status"], "failed")

    def test_unknown_eligibility(self):
        """Ignore client eligibility and preserve ANN-before-Logic ordering."""
        from services.preprocessing import prepare_request
        request = {**make_request("Urgent_Service_Request"), "eligibility": 1}
        self.assertEqual(prepare_request(request)["request"]["eligibility"], -1)

    def test_ann_helper_validation(self):
        """ANN helpers reject invalid data and the supplied dataset loads successfully."""
        from modules.ann.ann_features import make_feature_vector
        from modules.ann.make_dataset import make_dataset, load_dataset
        from modules.ann.mlp_model import train_mlp
        from modules.ann.perceptron import Perceptron
        self.assertEqual(make_feature_vector({})["status"], "error")
        self.assertEqual(make_dataset(sample_count=0)["status"], "error")
        self.assertEqual(load_dataset()["status"], "ok")
        self.assertEqual(train_mlp([], [])["status"], "error")
        self.assertEqual(Perceptron(7).predict([])["status"], "error")


class WebTests(unittest.TestCase):
    def setUp(self):
        """Creates a test client."""
        self.client = create_app().test_client()

    def test_home_page_loads(self):
        """Checks that the main page opens."""
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_options_endpoint(self):
        """Checks that the options endpoint sends the form choices."""
        options = self.client.get("/api/options").get_json()
        self.assertIn("Library", options["places"])
        self.assertEqual(len(options["fields_by_type"]), 5)

    def test_process_endpoint(self):
        """Checks that the process endpoint answers valid and broken JSON."""
        good = self.client.post("/api/process", json=make_request("Full_Service_Request"))
        self.assertEqual(good.get_json()["status"], "approved")
        broken = self.client.post("/api/process", data="not json", content_type="application/json")
        self.assertEqual(broken.get_json()["status"], "invalid")


if __name__ == "__main__":
    unittest.main()
