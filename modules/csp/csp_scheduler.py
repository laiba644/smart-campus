from modules import validate_text_fields

groups = ["G1", "G2", "G3", "G4", "G5", "G6"]
slot_times = {1: "09:00 AM", 2: "10:00 AM", 3: "11:00 AM", 4: "12:00 PM"}
rooms = ["AI_Lab", "Seminar_Room", "Exam_Hall"]


def schedule_request(request):
    """OWNER Member 2. TODO: give the group a conflict free slot and room using backtracking. Rooms must be campus places."""
    result = validate_text_fields(request, ["group"])
    if result["status"] == "error":
        return result
    if request["group"] not in groups:
        return {"status": "error", "message": "Unknown group."}
    return {"status": "ok", "group": request["group"], "time": slot_times[1], "room": rooms[0]}
