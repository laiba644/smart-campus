import unittest
from unittest.mock import patch
from app import create_app
from modules.search.comparison_runner import compare_routes
from modules.search.route_finder import find_route
from modules.search.search_algorithms import bfs, ucs, a_star
from services.campus_service import process_request
from services.search_visualizer_service import VISUALIZERS, process_visualization
class SearchTests(unittest.TestCase):
    def setUp(self):
        """Create a graph with different fewest-edge and least-cost routes."""
        self.graph = {
            "A": {"B": 1, "C": 10},
            "B": {"A": 1, "C": 1},
            "C": {},
            "D": {},
        }
    def test_bfs_chooses_fewest_edges(self):
        """Verify BFS chooses one expensive edge over two cheaper edges."""
        result = bfs(self.graph, "A", "C")
        self.assertEqual(result["path"], ["A", "C"])
        self.assertEqual(result["cost"], 1)
    def test_weighted_search_chooses_cheaper_route(self):
        """Verify UCS and A-star return the cheaper two-edge route."""
        for search in (ucs, a_star):
            with self.subTest(algorithm=search.__name__):
                result = search(self.graph, "A", "C")
                self.assertEqual(result["path"], ["A", "B", "C"])
                self.assertEqual(result["cost"], 2)
    def test_route_selection(self):
        """Verify operational routing selects the required algorithm."""
        cases = [
            (False, False, "BFS", 3),
            (False, True, "BFS", 3),
            (True, False, "UCS", 6),
            (True, True, "A*", 6),
        ]
        for weighted, heuristic, name, cost in cases:
            with self.subTest(algorithm=name, heuristic=heuristic):
                result = find_route("Hostel", "AI_Lab", weighted, heuristic)
                self.assertEqual(result["algorithm"], name)
                self.assertEqual(result["cost"], cost)
    def test_invalid_graph_costs(self):
        """Verify search rejects negative, nonnumeric, and nonfinite costs."""
        for cost in (-1, "two", True, float("nan"), float("inf")):
            graph = {
                "A": {"B": cost},
                "B": {},
            }
            for search in (bfs, ucs, a_star):
                with self.subTest(cost=cost, algorithm=search.__name__):
                    self.assertEqual(search(graph, "A", "B")["status"], "error")
    def test_visualizers_return_valid_routes(self):
        """Verify all nine visualizers return connected paths and correct costs."""
        weighted = {"UCS", "A*", "Greedy Best-First", "RBFS"}
        self.assertEqual(len(VISUALIZERS), 9)
        for name, search in VISUALIZERS.items():
            with self.subTest(algorithm=name):
                result = search(self.graph, "A", "C")
                self.assertEqual(result["status"], "ok")
                path = result["path"]
                self.assertEqual(path[0], "A")
                self.assertEqual(path[-1], "C")
                total = 0
                for first, second in zip(path, path[1:]):
                    self.assertIn(second, self.graph[first])
                    total += self.graph[first][second]
                expected = total if name in weighted else len(path) - 1
                self.assertEqual(result["cost"], expected)
                self.assertEqual(result["steps"][-1]["event"], "goal")
                self.assertEqual(result["steps"][-1]["path"], path)
    def test_same_source_and_destination(self):
        """Verify every visualizer returns a zero-cost single-node path."""
        for name, search in VISUALIZERS.items():
            with self.subTest(algorithm=name):
                result = search(self.graph, "A", "A")
                self.assertEqual(result["path"], ["A"])
                self.assertEqual(result["cost"], 0)
    def test_unreachable_and_invalid_locations(self):
        """Verify unreachable searches retain traces and invalid locations fail."""
        for name, search in VISUALIZERS.items():
            with self.subTest(algorithm=name):
                result = search(self.graph, "A", "D")
                self.assertEqual(result["status"], "error")
                self.assertEqual(result["steps"][-1]["event"], "failed")
                self.assertEqual(search(self.graph, "Missing", "C")["status"], "error")
    def test_zero_cost_cycle(self):
        """Verify all visualizers terminate correctly on a zero-cost cycle."""
        graph = {
            "A": {"B": 0},
            "B": {"A": 0, "C": 2},
            "C": {},
            "D": {},
        }
        for name, search in VISUALIZERS.items():
            with self.subTest(algorithm=name):
                self.assertEqual(search(graph, "A", "C")["status"], "ok")
                self.assertEqual(search(graph, "A", "D")["status"], "error")
    def test_dls_limit(self):
        """Verify DLS distinguishes a depth cutoff from a successful route."""
        graph = {
            "A": {"B": 1},
            "B": {"C": 1},
            "C": {},
        }
        search = VISUALIZERS["DLS"]
        limited = search(graph, "A", "C", 1)
        self.assertEqual(limited["status"], "error")
        self.assertTrue(limited["cutoff"])
        self.assertEqual(search(graph, "A", "C", 2)["path"], ["A", "B", "C"])
        for limit in (-1, True, "2"):
            self.assertEqual(search(graph, "A", "C", limit)["status"], "error")
    def test_trace_snapshots_are_independent(self):
        """Verify changing one saved queue snapshot does not change another."""
        result = VISUALIZERS["BFS"](self.graph, "A", "C")
        steps = result["steps"]
        self.assertEqual(steps[0]["frontier"], ["A"])
        second_frontier = steps[1]["frontier"][:]
        steps[0]["frontier"].append("Changed")
        self.assertEqual(steps[1]["frontier"], second_frontier)
        self.assertNotIn("Changed", result["path"])
    def test_comparison_keeps_other_results_after_dls_cutoff(self):
        """Verify DLS failure does not prevent the other comparison results."""
        result = compare_routes("Hostel", "AI_Lab", 0)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(len(result["results"]), 9)
        rows = {row["algorithm"]: row for row in result["results"]}
        self.assertEqual(rows["DLS"]["status"], "error")
        self.assertEqual(rows["UCS"]["status"], "ok")
        self.assertEqual(rows["UCS"]["cost"], 6)
        self.assertEqual(rows["UCS"]["cost_unit"], "road cost")
        self.assertEqual(rows["BFS"]["cost_unit"], "edges")
    def test_visualizer_request_validation(self):
        """Verify malformed visualization requests return errors."""
        requests = [
            None,
            [],
            {},
            {"source": "Hostel", "destination": "AI_Lab", "algorithm": []},
            {"source": "Hostel", "destination": "AI_Lab", "algorithm": "Unknown"},
        ]
        for request in requests:
            with self.subTest(request=request):
                self.assertEqual(process_visualization(request)["status"], "error")
class VisualizerWebTests(unittest.TestCase):
    def setUp(self):
        """Create a Flask test client without training the ANN."""
        app = create_app()
        app.config["TESTING"] = True
        self.client = app.test_client()
    def test_visualizer_page_and_assets(self):
        """Verify the visualizer page and its static files are accessible."""
        for path in (
            "/visualizer",
            "/static/visualizer.js",
            "/static/visualizer.css",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)
        home = self.client.get("/").get_data(as_text=True)
        self.assertIn('href="/visualizer"', home)
    def test_all_visualizer_endpoints(self):
        """Verify the visualization API supports all nine algorithms."""
        for name in VISUALIZERS:
            with self.subTest(algorithm=name):
                response = self.client.post("/api/visualize", json={
                    "source": "Hostel",
                    "destination": "AI_Lab",
                    "algorithm": name,
                    "depth_limit": 3,
                })
                self.assertEqual(response.status_code, 200)
                data = response.get_json()
                self.assertEqual(data["status"], "ok")
                self.assertEqual(data["algorithm"], name)
                self.assertEqual(data["steps"][-1]["event"], "goal")
    def test_api_invalid_json_and_cutoff(self):
        """Verify invalid JSON is rejected and DLS cutoff remains replayable."""
        response = self.client.post(
            "/api/visualize",
            data="{",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        response = self.client.post("/api/visualize", json={
            "source": "Hostel",
            "destination": "AI_Lab",
            "algorithm": "DLS",
            "depth_limit": 0,
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "error")
        self.assertEqual(data["steps"][-1]["event"], "failed")
class SearchIntegrationTests(unittest.TestCase):
    def make_request(self, name):
        """Build a full-service request for pipeline integration checks."""
        return {
            "user_name": name,
            "user_role": "Student",
            "request_type": "Full_Service_Request",
            "group": "G1",
            "source": "Hostel",
            "route_mode": "UCS",
            "severity": 3,
            "time_sensitivity": 3,
            "crowd_level": 3,
            "distance": 5,
        }
    def test_real_logic_rejection_stops_downstream_modules(self):
        """Verify real Logic rejection prevents CSP and Search calls."""
        priority = {
            "status": "ok",
            "priority": "Urgent",
            "confidence": 0.9,
        }
        with (
            patch("services.campus_service.predict_priority", return_value=priority),
            patch("services.campus_service.schedule_request") as scheduler,
            patch("services.campus_service.find_route") as search,
        ):
            result = process_request(self.make_request("Sara"))
        self.assertEqual(result["status"], "rejected")
        self.assertEqual(
            result["stages"],
            ["Input", "Router", "ANN", "Logic", "Response"],
        )
        scheduler.assert_not_called()
        search.assert_not_called()
    def test_search_uses_actual_assigned_room(self):
        """Verify real CSP output becomes the final Search destination."""
        priority = {
            "status": "ok",
            "priority": "Normal",
            "confidence": 0.8,
        }
        with patch("services.campus_service.predict_priority", return_value=priority):
            result = process_request(self.make_request("Ali"))
        self.assertEqual(result["status"], "approved")
        self.assertEqual(
            result["results"]["search"]["path"][-1],
            result["results"]["csp"]["room"],
        )
if __name__ == "__main__":
    unittest.main()