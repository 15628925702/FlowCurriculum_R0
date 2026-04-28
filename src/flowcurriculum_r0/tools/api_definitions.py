"""Tool API definitions for FlowCurriculum-R0."""
from __future__ import annotations

from typing import Any

# Define 10 realistic tool APIs
TOOL_APIS = {
    "search_restaurants": {
        "name": "search_restaurants",
        "description": "Search for restaurants by cuisine type and location",
        "parameters": {
            "cuisine": {"type": "string", "description": "Type of cuisine (e.g., Italian, Chinese)"},
            "location": {"type": "string", "description": "City or area"},
            "max_results": {"type": "integer", "description": "Maximum number of results", "default": 5}
        },
        "returns": "list of restaurant objects"
    },
    "book_table": {
        "name": "book_table",
        "description": "Book a table at a restaurant",
        "parameters": {
            "restaurant_id": {"type": "string", "description": "Restaurant ID"},
            "date": {"type": "string", "description": "Date in YYYY-MM-DD format"},
            "time": {"type": "string", "description": "Time in HH:MM format"},
            "party_size": {"type": "integer", "description": "Number of people"}
        },
        "returns": "booking confirmation with booking_id"
    },
    "check_availability": {
        "name": "check_availability",
        "description": "Check table availability at a restaurant",
        "parameters": {
            "restaurant_id": {"type": "string", "description": "Restaurant ID"},
            "date": {"type": "string", "description": "Date in YYYY-MM-DD format"},
            "time": {"type": "string", "description": "Time in HH:MM format"},
            "party_size": {"type": "integer", "description": "Number of people"}
        },
        "returns": "availability status (true/false)"
    },
    "get_menu": {
        "name": "get_menu",
        "description": "Get the menu of a restaurant",
        "parameters": {
            "restaurant_id": {"type": "string", "description": "Restaurant ID"}
        },
        "returns": "menu with items and prices"
    },
    "search_flights": {
        "name": "search_flights",
        "description": "Search for flights between two cities",
        "parameters": {
            "origin": {"type": "string", "description": "Origin city code"},
            "destination": {"type": "string", "description": "Destination city code"},
            "date": {"type": "string", "description": "Date in YYYY-MM-DD format"}
        },
        "returns": "list of flight options"
    },
    "book_flight": {
        "name": "book_flight",
        "description": "Book a flight",
        "parameters": {
            "flight_id": {"type": "string", "description": "Flight ID"},
            "passenger_name": {"type": "string", "description": "Passenger name"},
            "seat_preference": {"type": "string", "description": "Seat preference (window/aisle)"}
        },
        "returns": "booking confirmation"
    },
    "search_hotels": {
        "name": "search_hotels",
        "description": "Search for hotels in a location",
        "parameters": {
            "location": {"type": "string", "description": "City or area"},
            "check_in": {"type": "string", "description": "Check-in date YYYY-MM-DD"},
            "check_out": {"type": "string", "description": "Check-out date YYYY-MM-DD"},
            "guests": {"type": "integer", "description": "Number of guests"}
        },
        "returns": "list of hotel options"
    },
    "book_hotel": {
        "name": "book_hotel",
        "description": "Book a hotel room",
        "parameters": {
            "hotel_id": {"type": "string", "description": "Hotel ID"},
            "check_in": {"type": "string", "description": "Check-in date YYYY-MM-DD"},
            "check_out": {"type": "string", "description": "Check-out date YYYY-MM-DD"},
            "room_type": {"type": "string", "description": "Room type"},
            "guest_name": {"type": "string", "description": "Guest name"}
        },
        "returns": "booking confirmation"
    },
    "get_weather": {
        "name": "get_weather",
        "description": "Get weather forecast for a location",
        "parameters": {
            "location": {"type": "string", "description": "City name"},
            "date": {"type": "string", "description": "Date in YYYY-MM-DD format"}
        },
        "returns": "weather information"
    },
    "calculate_distance": {
        "name": "calculate_distance",
        "description": "Calculate distance between two locations",
        "parameters": {
            "origin": {"type": "string", "description": "Origin location"},
            "destination": {"type": "string", "description": "Destination location"}
        },
        "returns": "distance in kilometers"
    }
}


def get_tool_menu(domain: str = "restaurant") -> list[dict[str, Any]]:
    """Get relevant tools for a domain.

    Args:
        domain: Task domain

    Returns:
        List of tool definitions
    """
    if domain == "restaurant":
        tool_names = ["search_restaurants", "book_table", "check_availability", "get_menu"]
    elif domain == "travel":
        tool_names = ["search_flights", "book_flight", "search_hotels", "book_hotel", "get_weather"]
    else:
        tool_names = list(TOOL_APIS.keys())[:5]

    return [TOOL_APIS[name] for name in tool_names if name in TOOL_APIS]
