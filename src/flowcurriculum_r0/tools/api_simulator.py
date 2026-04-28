"""API simulator for FlowCurriculum-R0."""
from __future__ import annotations

import random
from typing import Any


class APISimulator:
    """Simulates tool API execution."""

    def __init__(self, seed: int | None = None):
        """Initialize simulator.

        Args:
            seed: Random seed for reproducibility
        """
        if seed is not None:
            random.seed(seed)

    def execute(self, api_name: str, parameters: dict[str, Any]) -> dict[str, Any]:
        """Execute a tool API call.

        Args:
            api_name: Name of the API to call
            parameters: API parameters

        Returns:
            API response
        """
        if api_name == "search_restaurants":
            return self._search_restaurants(**parameters)
        elif api_name == "book_table":
            return self._book_table(**parameters)
        elif api_name == "check_availability":
            return self._check_availability(**parameters)
        elif api_name == "get_menu":
            return self._get_menu(**parameters)
        elif api_name == "search_flights":
            return self._search_flights(**parameters)
        elif api_name == "book_flight":
            return self._book_flight(**parameters)
        elif api_name == "search_hotels":
            return self._search_hotels(**parameters)
        elif api_name == "book_hotel":
            return self._book_hotel(**parameters)
        elif api_name == "get_weather":
            return self._get_weather(**parameters)
        elif api_name == "calculate_distance":
            return self._calculate_distance(**parameters)
        else:
            return {"error": f"Unknown API: {api_name}"}

    def _search_restaurants(self, cuisine: str, location: str, max_results: int = 5) -> dict[str, Any]:
        """Simulate restaurant search."""
        restaurants = [
            {"id": f"rest_{i}", "name": f"{cuisine} Restaurant {i}", "location": location, "rating": round(random.uniform(3.5, 5.0), 1)}
            for i in range(1, min(max_results, 5) + 1)
        ]
        return {"results": restaurants, "count": len(restaurants)}

    def _book_table(self, restaurant_id: str, date: str, time: str, party_size: int) -> dict[str, Any]:
        """Simulate table booking."""
        if party_size > 10:
            return {"error": "Party size too large (max 10)"}
        if party_size < 1:
            return {"error": "Invalid party size"}

        return {
            "booking_id": f"BK{random.randint(10000, 99999)}",
            "restaurant_id": restaurant_id,
            "date": date,
            "time": time,
            "party_size": party_size,
            "status": "confirmed"
        }

    def _check_availability(self, restaurant_id: str, date: str, time: str, party_size: int) -> dict[str, Any]:
        """Simulate availability check."""
        available = random.random() > 0.3
        return {"available": available, "restaurant_id": restaurant_id}

    def _get_menu(self, restaurant_id: str) -> dict[str, Any]:
        """Simulate menu retrieval."""
        items = [
            {"name": "Pasta", "price": 15.99},
            {"name": "Pizza", "price": 12.99},
            {"name": "Salad", "price": 8.99}
        ]
        return {"restaurant_id": restaurant_id, "items": items}

    def _search_flights(self, origin: str, destination: str, date: str) -> dict[str, Any]:
        """Simulate flight search."""
        flights = [
            {"id": f"FL{i}", "origin": origin, "destination": destination, "date": date, "price": random.randint(100, 500)}
            for i in range(1, 4)
        ]
        return {"results": flights, "count": len(flights)}

    def _book_flight(self, flight_id: str, passenger_name: str, seat_preference: str) -> dict[str, Any]:
        """Simulate flight booking."""
        return {
            "booking_id": f"FB{random.randint(10000, 99999)}",
            "flight_id": flight_id,
            "passenger_name": passenger_name,
            "seat": f"{random.randint(1, 30)}{random.choice(['A', 'B', 'C', 'D', 'E', 'F'])}",
            "status": "confirmed"
        }

    def _search_hotels(self, location: str, check_in: str, check_out: str, guests: int) -> dict[str, Any]:
        """Simulate hotel search."""
        hotels = [
            {"id": f"hotel_{i}", "name": f"Hotel {i}", "location": location, "price_per_night": random.randint(80, 300)}
            for i in range(1, 4)
        ]
        return {"results": hotels, "count": len(hotels)}

    def _book_hotel(self, hotel_id: str, check_in: str, check_out: str, room_type: str, guest_name: str) -> dict[str, Any]:
        """Simulate hotel booking."""
        return {
            "booking_id": f"HB{random.randint(10000, 99999)}",
            "hotel_id": hotel_id,
            "check_in": check_in,
            "check_out": check_out,
            "room_type": room_type,
            "guest_name": guest_name,
            "status": "confirmed"
        }

    def _get_weather(self, location: str, date: str) -> dict[str, Any]:
        """Simulate weather retrieval."""
        conditions = ["sunny", "cloudy", "rainy", "partly cloudy"]
        return {
            "location": location,
            "date": date,
            "condition": random.choice(conditions),
            "temperature": random.randint(15, 30),
            "humidity": random.randint(40, 80)
        }

    def _calculate_distance(self, origin: str, destination: str) -> dict[str, Any]:
        """Simulate distance calculation."""
        return {
            "origin": origin,
            "destination": destination,
            "distance_km": random.randint(10, 500)
        }
