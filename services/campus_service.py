from math import isfinite
from modules.ann.priority_module import predict_priority
from modules.csp.csp_scheduler import groups, schedule_request
from modules.logic.logic_module import check_request
from modules.search.campus_graph import locations, roads
from modules.search.route_finder import find_route
from services.final_response import build_response
from services.preprocessing import (
    courses, fields_by_type, place_names, prepare_request, request_types, roles, route_modes,
)
from services.router import get_pipeline


def run_ann(request, results):
    """Runs the ANN step."""
    return predict_priority(request)


def run_logic(request, results):
    """Runs the logic step."""
    return check_request(request)


def run_csp(request, results):
    """Runs the CSP step."""
    if results.get("logic", {}).get("allowed") is not True:
        return {"status": "error", "message": "Logic must allow CSP first."}
    return schedule_request(request)


def run_search(request, results):
    """Runs the search step. A scheduled room becomes the destination."""
    destination = results["csp"]["room"] if "csp" in results else request["destination"]
    mode = request["route_mode"]
    return find_route(request["source"], destination, weighted=mode != "BFS", has_heuristic=mode == "A*")


step_functions = {
    "ann": run_ann,
    "logic": run_logic,
    "csp": run_csp,
    "search": run_search,
}


result_types = {
    "ann": {"status": str, "priority": str, "confidence": (int, float)},
    "logic": {"allowed": bool, "reason": str, "proof": list},
    "csp": {"status": str, "group": str, "time": str, "room": str},
    "search": {"status": str, "algorithm": str, "path": list, "cost": (int, float), "explored": list},
}


def validate_result(step, result):
    """Reject malformed module results before they reach response formatting."""
    error = {"status": "error", "message": step + " returned an invalid result."}
    if not isinstance(result, dict):
        return error
    if result.get("status") == "error":
        return result if isinstance(result.get("message"), str) else error
    for key, expected in result_types[step].items():
        if not isinstance(result.get(key), expected):
            return error
    if step != "logic" and result["status"] != "ok":
        return error
    for key in ("confidence", "cost"):
        if key in result:
            value = result[key]
            try:
                valid = type(value) in (int, float) and isfinite(value) and value >= 0
            except OverflowError:
                valid = False
            if not valid:
                return error
    if step == "ann":
        if result["priority"] not in ("Low", "Normal", "High", "Urgent") or result["confidence"] > 1:
            return error
    for key in ("proof", "path", "explored"):
        if key in result and not all(isinstance(item, str) for item in result[key]):
            return error
    return result


def step_failed(step, result):
    """Checks if a step result must stop the pipeline."""
    if result.get("status") == "error":
        return True
    return step == "logic" and result["allowed"] is False


def process_request(raw_request):
    """Runs the whole flow: preprocessing, router, modules and final response."""
    prepared = prepare_request(raw_request)
    if not prepared["ok"]:
        return build_response({}, {}, prepared["errors"])
    request = prepared["request"]
    results = {}
    for step in get_pipeline(request["request_type"]):
        try:
            result = step_functions[step](request, results)
            result = validate_result(step, result)
        except Exception:
            result = {"status": "error", "message": step + " could not complete."}
        results[step] = result
        if step_failed(step, results[step]):
            break
    return build_response(request, results, [])


def get_options():
    """Returns every choice the form needs and which fields each request type uses."""
    return {
        "roles": roles,
        "request_types": request_types,
        "courses": courses,
        "groups": groups,
        "places": place_names,
        "route_modes": route_modes,
        "fields_by_type": fields_by_type,
        "map": {"locations": locations, "roads": roads},
    }
