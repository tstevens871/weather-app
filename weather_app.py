import requests
import sys

def get_weather(city_name):
    """
    Fetch weather data from Open-Meteo API for a given city.
    Returns the API response as a dictionary.
    """
    try:
        # First, geocode the city name to get coordinates
        geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
        geocoding_params = {
            "name": city_name,
            "count": 1,
            "language": "en",
            "format": "json"
        }
        
        geocoding_response = requests.get(geocoding_url, params=geocoding_params)
        geocoding_response.raise_for_status()
        geocoding_data = geocoding_response.json()
        
        # Check if any results were found
        if "results" not in geocoding_data or len(geocoding_data["results"]) == 0:
            return None
        
        # Extract coordinates from the first result
        location = geocoding_data["results"][0]
        latitude = location["latitude"]
        longitude = location["longitude"]
        location_name = location.get("name", city_name)
        country = location.get("country", "")
        
        # Now fetch weather data for these coordinates
        weather_url = "https://api.open-meteo.com/v1/forecast"
        weather_params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,weather_code"
        }
        
        weather_response = requests.get(weather_url, params=weather_params)
        weather_response.raise_for_status()
        weather_data = weather_response.json()
        
        # Add location info to the response
        weather_data["location"] = location_name
        weather_data["country"] = country
        
        return weather_data
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching weather data: {e}")
        return None

def parse_weather(weather_data):
    """
    Parse weather data and extract relevant information.
    Returns a formatted string with weather information.
    """
    if weather_data is None:
        return "City not found. Please try another city."
    
    try:
        current = weather_data.get("current", {})
        location = weather_data.get("location", "Unknown")
        country = weather_data.get("country", "")
        
        temperature = current.get("temperature_2m", "N/A")
        humidity = current.get("relative_humidity_2m", "N/A")
        weather_code = current.get("weather_code", None)
        
        # Convert weather code to description
        weather_description = get_weather_description(weather_code)
        
        location_str = f"{location}, {country}" if country else location
        
        return f"""
Weather for {location_str}:
  Temperature: {temperature}°C
  Conditions: {weather_description}
  Humidity: {humidity}%
"""
    except Exception as e:
        print(f"Error parsing weather data: {e}")
        return "Error parsing weather data."

def get_weather_description(code):
    """
    Convert WMO weather code to a human-readable description.
    """
    weather_codes = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Foggy",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }
    return weather_codes.get(code, "Unknown")

def main():
    """
    Main function to run the weather app.
    Prompts user for a city and displays weather.
    """
    print("=== Simple Weather App ===")
    print("Powered by Open-Meteo API\n")
    sys.stdout.flush()
    
    while True:
        sys.stdout.write("Enter a city name (or 'quit' to exit): ")
        sys.stdout.flush()
        city = input().strip()
        
        if city.lower() == "quit":
            print("Goodbye!")
            break
        
        if not city:
            print("Please enter a valid city name.\n")
            continue
        
        print(f"\nFetching weather for {city}...")
        sys.stdout.flush()
        weather_data = get_weather(city)
        weather_info = parse_weather(weather_data)
        print(weather_info)
        sys.stdout.flush()

if __name__ == "__main__":
    main()
