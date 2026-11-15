locations = {
    "Main_Gate": (0, 4),
    "Parking": (2, 4),
    "Admin_Block": (3, 5),
    "Student_Services": (6, 5),
    "Exam_Hall": (8, 5),
    "Seminar_Room": (10, 4),
    "Bus_Stop": (0, 1),
    "Medical_Center": (1, 1),
    "Hostel": (2, 0),
    "Cafeteria": (4, 1),
    "Library": (6, 2),
    "Science_Block": (7, 1),
    "AI_Lab": (9, 2),
}

roads = [
    ("Main_Gate", "Admin_Block", 4),
    ("Main_Gate", "Parking", 2),
    ("Main_Gate", "Bus_Stop", 1),
    ("Main_Gate", "Hostel", 5),
    ("Admin_Block", "Student_Services", 1),
    ("Admin_Block", "Exam_Hall", 2),
    ("Student_Services", "Library", 2),
    ("Exam_Hall", "Seminar_Room", 1),
    ("Exam_Hall", "Science_Block", 3),
    ("Parking", "Bus_Stop", 2),
    ("Parking", "Science_Block", 3),
    ("Bus_Stop", "Medical_Center", 2),
    ("Medical_Center", "Hostel", 3),
    ("Hostel", "Cafeteria", 2),
    ("Cafeteria", "Science_Block", 3),
    ("Cafeteria", "Library", 2),
    ("Library", "AI_Lab", 3),
    ("Science_Block", "AI_Lab", 1),
    ("Science_Block", "Seminar_Room", 2),
]


def build_graph():
    """Builds the campus graph as a dictionary: place -> {neighbor: distance}."""
    graph = {place: {} for place in sorted(locations)}
    for place_a, place_b, distance in roads:
        graph[place_a][place_b] = distance
        graph[place_b][place_a] = distance
    return graph


campus_graph = build_graph()
