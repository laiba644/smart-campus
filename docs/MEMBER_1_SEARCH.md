# Member 1: Search and Navigation (15 marks)

## What this module does
It finds the route between two places on the campus map. The campus map is a graph: places are nodes and roads are edges with a distance. This is like a small Google Maps for the university.

Used by: `Navigation_Only` and `Full_Service_Request` (after CSP gives a room, the room becomes the destination).

## Your files (`modules/search/`)
| File | What to do |
|---|---|
| `campus_graph.py` | **Already filled** with 13 sample places, coordinates and roads; their exact match to the linked PDF diagram has not been verified. Check it once against the weighted diagram and fix any weight that is wrong. |
| `search_algorithms.py` | Write `bfs`, `ucs`, `a_star`. Delete `dummy_result` when done. |
| `route_finder.py` | Keep the policy (BFS, A*, UCS). Add input validation and clear errors. |

## The policy (from the project PDF)
- **BFS**: unweighted problem. Finds the path with the fewest roads. Ignores distances.
- **A\***: weighted problem when a heuristic exists. Finds the lowest total distance with an admissible heuristic; it is not always faster than UCS.
- **UCS**: weighted problem without a heuristic. Finds the lowest total distance.

## Function contracts
Each algorithm: `algorithm(graph, start, goal)` returns `{"path": [...], "cost": number, "explored": [...]}` or `None` if there is no path. `graph` is a dictionary: `graph[place]` is `{neighbor: distance}`.

`find_route(source, goal, weighted, has_heuristic)` returns
`{"status": "ok", "algorithm", "path", "cost", "explored"}` or `{"status": "error", "message": "..."}`.

## To-do (in this order)
1. Check `campus_graph.py` against the diagram.
2. Write `bfs` with a queue and a visited set. Test 2 or 3 routes by hand.
3. Write `ucs` with a priority queue (`heapq`). Compare with BFS.
4. Write the heuristic: straight line distance between coordinates (`locations`). **Important:** the heuristic must never be bigger than the real road cost, or A* can give a wrong path. Some roads are shorter than the straight line (for example Admin_Block to Student_Services), so multiply the straight line distance by a safe scale. Find the scale as the smallest `road weight / straight distance` over all roads.
5. Write `a_star`. It must give the same cost as UCS for every pair of places (test this with a loop).
6. In `route_finder.py` validate place names (accept `main gate` and `Main_Gate`), unknown or empty places, and return an error dictionary instead of crashing.
7. Test alone, take screenshots for the report.

## Test your module alone
```python
from modules.search.route_finder import find_route
print(find_route("Hostel", "AI_Lab", weighted=True, has_heuristic=True))
print(find_route("Main_Gate", "Library", weighted=False, has_heuristic=False))
print(find_route("Moon", "Library", True, True))
```
Then run `python app.py` and try `Navigation_Only` in the web page. The route is drawn in green on the map.

## Report: what to write
Graph model, why BFS/UCS/A* are used, the heuristic and why it is admissible, sample routes with screenshots.

The dummy route is visibly labeled in the GUI and may not follow actual roads. Implement the real algorithms before interpreting its cost or path. Algorithm helpers now return an error dictionary on invalid inputs; route_finder passes it through.
