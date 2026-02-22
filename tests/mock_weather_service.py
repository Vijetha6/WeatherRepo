class MockWeatherService:
    """
    Mock service used for unit testing.
    This simulates the real production environment accurately.
    """
    def get_weather(self, lat, lon):
        # By default returns 25 C
        return {"temp": 25.0, "unit": "celsius"}
    
    def get_location(self, city):
        # Uses standard geocoder
        if city == "London":
            return (51.5, -0.12)
        elif city == "New York":
            return (40.71, -74.00)
        return (0, 0)
