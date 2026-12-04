"""
Smart Campus AI Decision Support and Automation System - Terminal (CMD) version.

import argparse
import json
import os
import sys

from modules.csp import csp_scheduler
from modules.logic import knowledge_base as kb
from services.campus_service import get_options, process_request
from services.preprocessing import fields_by_type, number_ranges
from services.search_comparison_service import process_comparison
from services.search_visualizer_service import VISUALIZERS, process_visualization

LINE_WIDTH = 78
COLORS = {
    "title": "\033[96m", "ok": "\033[92m", "bad": "\033[91m", "warn": "\033[93m",
    "dim": "\033[90m", "bold": "\033[1m", "end": "\033[0m",
}
settings = {"color": True}

STATUS_COLORS = {"approved": "ok", "rejected": "bad", "failed": "bad", "invalid": "warn"}

DEMO_REQUESTS = [
    ("Navigation (UCS)", {
        "user_name": "Ali", "user_role": "Student", "request_type": "Navigation_Only",
        "source": "Hostel", "destination": "AI_Lab", "route_mode": "UCS"}),
    ("Eligibility approval", {
        "user_name": "Ali", "user_role": "Student", "request_type": "Eligibility_Check", "course": "AI"}),
    ("Eligibility rejection", {
        "user_name": "Sara", "user_role": "Student", "request_type": "Eligibility_Check", "course": "AI"}),
    ("Scheduling", {
        "user_name": "Ali", "user_role": "Student", "request_type": "Booking_or_Scheduling", "group": "G1"}),
    ("Scheduling rejected by Logic", {
        "user_name": "Hamza", "user_role": "Student", "request_type": "Booking_or_Scheduling", "group": "G1"}),
    ("Urgent service", {
        "user_name": "Dr_Khan", "user_role": "Instructor", "request_type": "Urgent_Service_Request",
        "severity": 5, "time_sensitivity": 5, "crowd_level": 4, "distance": 2}),
    ("Full service (A*)", {
        "user_name": "Ali", "user_role": "Student", "request_type": "Full_Service_Request", "group": "G1",
        "source": "Hostel", "route_mode": "A*", "severity": 4, "time_sensitivity": 4,
        "crowd_level": 3, "distance": 5}),
]


# -----------------------------------------------------------------------------
# Small printing helpers
# -----------------------------------------------------------------------------


def paint(text, color):
    """Wrap text in an ANSI color code when colors are on."""
    if not settings["color"] or color not in COLORS:
        return text
    return COLORS[color] + text + COLORS["end"]


def print_title(text):
    """Print a boxed section title."""
    print()
    print(paint("=" * LINE_WIDTH, "title"))
    print(paint("  " + text, "title"))
    print(paint("=" * LINE_WIDTH, "title"))


def print_sub(text):
    """Print a small sub-heading."""
    print()
    print(paint("-- " + text + " " + "-" * max(0, LINE_WIDTH - len(text) - 4), "bold"))


def print_table(headers, rows):
    """Print a simple aligned text table."""
    rows = [[str(cell) for cell in row] for row in rows]
    widths = [len(header) for header in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))
    line = "  ".join(header.ljust(widths[index]) for index, header in enumerate(headers))
    print(paint(line, "bold"))
    print("  ".join("-" * width for width in widths))
    for row in rows:
        print("  ".join(cell.ljust(widths[index]) for index, cell in enumerate(row)))


# -----------------------------------------------------------------------------
# Safe input helpers (never crash on wrong input)
# -----------------------------------------------------------------------------


def ask_text(prompt, default=None):
    """Ask for non-empty text. Enter keeps the default if there is one."""
    while True:
        hint = " [" + str(default) + "]" if default is not None else ""
        value = input(prompt + hint + ": ").strip()
        if value:
            return value
        if default is not None:
            return default
        print(paint("  Please type a value.", "warn"))


def ask_choice(prompt, options, default=None):
    """Show numbered options and return the chosen option. Accepts the number or the name."""
    print(prompt)
    for index, option in enumerate(options, start=1):
        print("   " + str(index) + ". " + str(option))
    while True:
        hint = " [" + str(default) + "]" if default is not None else ""
        value = input("  Choose 1-" + str(len(options)) + hint + ": ").strip()
        if not value and default is not None:
            return default
        if value.isdigit() and 1 <= int(value) <= len(options):
            return options[int(value) - 1]
        for option in options:
            if value.lower() == str(option).lower():
                return option
        print(paint("  Invalid choice, try again.", "warn"))


def ask_number(prompt, low, high, default=None):
    """Ask for a number inside [low, high]."""
    while True:
        hint = " [" + str(default) + "]" if default is not None else ""
        value = input(prompt + " (" + str(low) + "-" + str(high) + ")" + hint + ": ").strip()
        if not value and default is not None:
            return default
        try:
            number = float(value)
        except ValueError:
            print(paint("  Please type a number.", "warn"))
            continue
        if low <= number <= high:
            return int(number) if number.is_integer() else number
        print(paint("  Number must be from " + str(low) + " to " + str(high) + ".", "warn"))


def pause():
    """Wait for Enter before going back to the menu."""
    input(paint("\nPress Enter to return to the menu...", "dim"))


# -----------------------------------------------------------------------------
# Campus request (same pipeline as the GUI form)
# -----------------------------------------------------------------------------


def print_response(raw_request, response):
    """Print the final response of process_request in a readable terminal layout."""
    status = response["status"]
    print_sub("Request")
    for key, value in raw_request.items():
        print("  " + key.ljust(17) + ": " + str(value))
    print_sub("Pipeline")
    print("  " + "  ->  ".join(response["stages"]))
    results = response.get("results", {})
    if "ann" in results:
        print_sub("ANN Priority Module")
        ann = results["ann"]
        if ann.get("status") == "error":
            print(paint("  Error: " + ann["message"], "bad"))
        else:
            print("  Priority   : " + paint(ann["priority"], "bold"))
            print("  Confidence : " + str(round(ann["confidence"] * 100, 1)) + "%")
            print(paint("  (ANN only predicts priority, it never approves or rejects.)", "dim"))
    if "logic" in results:
        print_sub("Logic / Knowledge Base")
        logic = results["logic"]
        if logic.get("status") == "error":
            print(paint("  Error: " + logic["message"], "bad"))
        else:
            verdict = paint("ALLOWED", "ok") if logic["allowed"] else paint("NOT ALLOWED", "bad")
            print("  Decision : " + verdict)
            print("  Reason   : " + logic["reason"])
            print("  Proof    :")
            for line in logic["proof"]:
                print("    " + line)
    if "csp" in results:
        print_sub("CSP Scheduler")
        csp = results["csp"]
        if csp.get("status") == "error":
            print(paint("  Error: " + csp["message"], "bad"))
        else:
            print("  Group : " + csp["group"])
            print("  Time  : " + csp["time"])
            print("  Room  : " + csp["room"])
    if "search" in results:
        print_sub("Search & Navigation")
        search = results["search"]
        if search.get("status") == "error":
            print(paint("  Error: " + search["message"], "bad"))
        else:
            unit = "edges" if search["algorithm"] == "BFS" else "road cost"
            print("  Algorithm : " + search["algorithm"])
            print("  Route     : " + " -> ".join(search["path"]))
            print("  Cost      : " + str(search["cost"]) + " (" + unit + ")")
            print("  Explored  : " + ", ".join(search["explored"]))
    print_sub("Final Response")
    print("  " + paint(response["headline"], STATUS_COLORS.get(status, "bold")))
    print("  " + response["summary"])


def collect_request():
    """Ask the user for every field the chosen request type needs and return the raw request."""
    options = get_options()
    raw = {}
    raw["user_name"] = ask_text("User name (e.g. Ali, Sara, Hamza, Bilal, Dr_Khan, Noor)")
    raw["user_role"] = ask_choice("User role:", options["roles"])
    raw["request_type"] = ask_choice("Request type:", options["request_types"])
    for field in fields_by_type[raw["request_type"]]:
        if field == "course":
            raw[field] = ask_choice("Course:", options["courses"])
        elif field == "group":
            raw[field] = ask_choice("Group:", options["groups"])
        elif field in ("source", "destination"):
            raw[field] = ask_choice(field.capitalize() + ":", options["places"])
        elif field == "route_mode":
            raw[field] = ask_choice("Route mode:", options["route_modes"])
        elif field in number_ranges:
            low, high = number_ranges[field]
            raw[field] = ask_number(field.replace("_", " ").capitalize(), low, high)
    return raw


def menu_new_request():
    """Menu 1: build a request step by step and process it through the full pipeline."""
    print_title("New Campus Request")
    raw = collect_request()
    print_response(raw, process_request(raw))


def menu_demo():
    """Menu 2: run the ready-made sample requests one after another."""
    print_title("Demo Requests")
    for title, raw in DEMO_REQUESTS:
        print()
        print(paint("#" * LINE_WIDTH, "dim"))
        print(paint("  DEMO: " + title, "bold"))
        print_response(raw, process_request(raw))


# -----------------------------------------------------------------------------
# Search tools (same as the comparison and visualizer pages)
# -----------------------------------------------------------------------------


def menu_compare():
    """Menu 3: compare all nine search algorithms on one source and destination."""
    print_title("Search Algorithm Comparison")
    places = get_options()["places"]
    source = ask_choice("Source:", places, "Hostel")
    destination = ask_choice("Destination:", places, "AI_Lab")
    depth = ask_number("Depth limit for DLS", 0, 20, 3)
    result = process_comparison({"source": source, "destination": destination, "depth_limit": int(depth)})
    if result.get("status") == "error":
        print(paint("Error: " + result["message"], "bad"))
        return
    rows = []
    for row in result["results"]:
        path = " -> ".join(row["path"]) if row["path"] else paint(row["message"] or "no route", "warn")
        cost = "-" if row["cost"] is None else str(row["cost"]) + " " + row["cost_unit"]
        rows.append([row["algorithm"], cost, row["nodes_processed"], path])
    print()
    print_table(["Algorithm", "Cost", "Processed", "Path"], rows)
    print(paint("\nNote: edge counts and road costs are different units.", "dim"))


def menu_trace():
    """Menu 4: print the recorded search steps (the terminal version of the visualizer page)."""
    print_title("Search Step-by-Step Trace")
    places = get_options()["places"]
    algorithm = ask_choice("Algorithm:", list(VISUALIZERS), "A*")
    source = ask_choice("Source:", places, "Hostel")
    destination = ask_choice("Destination:", places, "AI_Lab")
    request = {"algorithm": algorithm, "source": source, "destination": destination}
    if algorithm == "DLS":
        request["depth_limit"] = int(ask_number("Depth limit", 0, 20, 3))
    result = process_visualization(request)
    if "steps" not in result:
        print(paint("Error: " + result.get("message", "Search failed."), "bad"))
        return
    print()
    for number, step in enumerate(result["steps"], start=1):
        frontier = ", ".join(str(item) for item in step.get("frontier", []))
        print(paint(str(number).rjust(3) + ". [" + step["event"] + "] ", "bold") + step["message"])
        if frontier:
            print(paint("       frontier: " + frontier, "dim"))
    print_sub("Result")
    if result.get("status") == "ok":
        print("  Route : " + " -> ".join(result["path"]))
        print("  Cost  : " + str(result["cost"]) + " " + result["cost_unit"])
    else:
        print(paint("  " + result.get("message", "No route found."), "warn"))


# -----------------------------------------------------------------------------
# CSP, KB and ANN inspection
# -----------------------------------------------------------------------------


def menu_timetable():
    """Menu 5: show the complete conflict-free timetable and the solver statistics."""
    print_title("CSP Timetable (all groups)")
    schedule = csp_scheduler.solve_schedule()
    if schedule is None:
        print(paint("No conflict-free schedule exists.", "bad"))
        return
    rows = [[group, csp_scheduler.slot_times[schedule[group][0]], schedule[group][1]]
            for group in csp_scheduler.groups]
    print_table(["Group", "Time", "Room"], rows)
    print_sub("Constraints")
    for group_a, group_b, kind in csp_scheduler.constraints:
        print("  " + group_a + " - " + group_b + " : " + kind)
    print("  every pair: never the same slot AND the same room")
    problems = csp_scheduler.check_schedule(schedule)
    print_sub("Verification")
    print("  " + (paint("All constraints satisfied.", "ok") if not problems else paint("; ".join(problems), "bad")))
    print("  Backtracking nodes: " + str(csp_scheduler.search_stats["nodes"])
          + ", backtracks: " + str(csp_scheduler.search_stats["backtracks"]))


def menu_knowledge_base():
    """Menu 6: show facts, rules, every derived fact, and a proof for one chosen fact."""
    print_title("Knowledge Base & Forward Chaining")
    facts = kb.get_starting_facts()
    rules = kb.get_rules()
    print_sub("Starting facts (" + str(len(facts)) + ")")
    for fact in sorted(facts):
        print("  " + kb.fact_to_text(fact))
    print_sub("Rules")
    for name, premises, conclusion in rules:
        left = " AND ".join(kb.fact_to_text(premise) for premise in premises)
        print("  " + name + ": " + left + "  =>  " + kb.fact_to_text(conclusion))
    all_facts, how_made = kb.forward_chaining(facts, rules)
    derived = sorted(how_made)
    print_sub("Derived facts (" + str(len(derived)) + ")")
    for index, fact in enumerate(derived, start=1):
        print("  " + str(index).rjust(2) + ". " + kb.fact_to_text(fact) + paint("   by " + how_made[fact][0], "dim"))
    choice = input("\nType a number to see its proof (Enter to skip): ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(derived):
        print_sub("Proof")
        for line in kb.explain_fact(derived[int(choice) - 1], how_made):
            print("  " + line)


def menu_ann():
    """Menu 7: train and evaluate the Perceptron and MLP and print the metrics."""
    print_title("ANN Evaluation (Perceptron + MLP)")
    print(paint("Training on the synthetic dataset, please wait...", "dim"))
    from modules.ann.evaluate import evaluate_models
    result = evaluate_models()
    if result.get("status") == "error":
        print(paint("Error: " + result["message"], "bad"))
        return
    print("  Train / test samples : " + str(result["train_count"]) + " / " + str(result["test_count"]))
    print("  Class counts         : " + ", ".join(k + "=" + str(v) for k, v in result["class_counts"].items()))
    print("  Perceptron accuracy  : " + str(round(result["perceptron_accuracy"] * 100, 2))
          + "%  (High/Urgent vs Low/Normal, " + str(result["perceptron_epochs"]) + " epochs)")
    print("  MLP accuracy         : " + str(round(result["mlp_accuracy"] * 100, 2)) + "%  (4 classes)")
    print_sub("MLP confusion matrix (rows = actual, columns = predicted)")
    labels = result["class_order"]
    rows = [[labels[index]] + values for index, values in enumerate(result["confusion_matrix"])]
    print_table(["actual \\ pred"] + labels, rows)


# -----------------------------------------------------------------------------
# AIMA cross-check testing
# -----------------------------------------------------------------------------


def run_aima_testing():
    """Run every AIMA cross-check, print a report, and return True when all checks pass."""
    print_title("AIMA Cross-Check Testing")
    print(paint("Our manual modules are compared with the AIMA-Python textbook algorithms.", "dim"))
    from services.aima_verification import run_all_checks
    report = run_all_checks()
    for check in report["checks"]:
        print_sub(check["name"])
        verdict = paint("PASS", "ok") if check["passed"] else paint("FAIL", "bad")
        print("  Result      : " + verdict + "  (" + str(check["checked"]) + " comparisons)")
        for line in check["details"]:
            print("  " + line)
        for failure in check["failures"][:15]:
            print(paint("  x " + failure, "bad"))
        if len(check["failures"]) > 15:
            print(paint("  ... " + str(len(check["failures"]) - 15) + " more", "bad"))
    print_sub("Summary")
    rows = [[check["name"], check["checked"], "PASS" if check["passed"] else "FAIL"] for check in report["checks"]]
    print_table(["Module check", "Comparisons", "Result"], rows)
    final = "ALL AIMA CHECKS PASSED" if report["passed"] else "SOME AIMA CHECKS FAILED"
    print("\n  " + paint(final, "ok" if report["passed"] else "bad"))
    print(paint("  ANN is not compared: AIMA's learning.py needs its aima-data submodule and is a\n"
                "  different model, so ANN is verified by its own unit tests and evaluation instead.", "dim"))
    return report["passed"]


# -----------------------------------------------------------------------------
# Main menu
# -----------------------------------------------------------------------------


MENU = [
    ("New campus request (full AI pipeline)", menu_new_request),
    ("Run demo requests", menu_demo),
    ("Compare all 9 search algorithms", menu_compare),
    ("Search step-by-step trace (visualizer)", menu_trace),
    ("CSP timetable for all groups", menu_timetable),
    ("Knowledge base, derived facts and proofs", menu_knowledge_base),
    ("ANN evaluation (accuracy + confusion matrix)", menu_ann),
    ("AIMA cross-check testing", run_aima_testing),
]


def main_menu():
    """Show the main menu in a loop until the user chooses Exit."""
    while True:
        print_title("SMART CAMPUS AI - Decision Support & Automation System (CMD)")
        for index, (label, _) in enumerate(MENU, start=1):
            print("   " + str(index) + ". " + label)
        print("   0. Exit")
        choice = input("\nEnter choice: ").strip()
        if choice == "0":
            print("Allah Hafiz!")
            return
        if not choice.isdigit() or not 1 <= int(choice) <= len(MENU):
            print(paint("Invalid choice, type a number from 0 to " + str(len(MENU)) + ".", "warn"))
            continue
        try:
            MENU[int(choice) - 1][1]()
        except KeyboardInterrupt:
            print(paint("\nCancelled.", "warn"))
        except Exception as error:   # keep the menu alive on any unexpected error
            print(paint("\nSomething went wrong: " + str(error), "bad"))
        pause()


def parse_arguments():
    """Read the command-line options."""
    parser = argparse.ArgumentParser(description="Smart Campus AI - terminal version")
    parser.add_argument("--demo", action="store_true", help="run the sample requests and exit")
    parser.add_argument("--aima", action="store_true", help="run AIMA cross-check testing and exit")
    parser.add_argument("--json", help="process one request given as JSON text and exit")
    parser.add_argument("--no-color", action="store_true", help="turn off colors")
    return parser.parse_args()


def main():
    """Entry point: run one command-line mode, or open the interactive menu."""
    arguments = parse_arguments()
    settings["color"] = not arguments.no_color and sys.stdout.isatty()
    if os.name == "nt":
        os.system("")   # turns on ANSI colors in Windows CMD / PowerShell
    try:
        if arguments.json:
            try:
                raw = json.loads(arguments.json)
            except json.JSONDecodeError as error:
                print("Invalid JSON: " + str(error))
                return 2
            print_title("Campus Request")
            response = process_request(raw)
            print_response(raw if isinstance(raw, dict) else {"input": raw}, response)
            return 0 if response["status"] in ("approved", "rejected") else 1
        if arguments.demo:
            menu_demo()
            return 0
        if arguments.aima:
            return 0 if run_aima_testing() else 1
        main_menu()
        return 0
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
