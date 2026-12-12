import math

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat/2)**2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

def cluster_deliveries(orders: list[dict], radius_km: float = 3.0) -> list[list[dict]]:
    """
    Group orders into clusters where all orders are within radius_km of each other.
    Uses greedy single-linkage clustering.
    """
    clusters = []
    assigned = set()
    for i, order in enumerate(orders):
        if i in assigned:
            continue
        cluster = [order]
        assigned.add(i)
        for j, other in enumerate(orders):
            if j not in assigned:
                dist = haversine_km(order["lat"], order["lng"], other["lat"], other["lng"])
                if dist <= radius_km:
                    cluster.append(other)
                    assigned.add(j)
        clusters.append(cluster)
    return clusters

def nearest_neighbor_route(points: list[dict]) -> list[dict]:
    """
    Nearest-neighbor TSP heuristic. Returns ordered list of delivery stops.
    Each point: {lat, lng, order_id, address, customer_name}
    """
    if not points:
        return []
    unvisited = list(range(len(points)))
    route = [points[0]]
    unvisited.remove(0)
    while unvisited:
        last = route[-1]
        nearest = min(unvisited,
                      key=lambda i: haversine_km(last["lat"], last["lng"],
                                                  points[i]["lat"], points[i]["lng"]))
        route.append(points[nearest])
        unvisited.remove(nearest)
    return route
