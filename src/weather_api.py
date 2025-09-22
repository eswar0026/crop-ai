"""
Weather API integration for real-time weather data
"""

import requests
import json
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

class WeatherAPI:
    def __init__(self):
        # Using OpenWeatherMap API (free tier available)
        self.api_key = os.getenv('OPENWEATHER_API_KEY', 'your_api_key_here')
        self.base_url = "http://api.openweathermap.org/data/2.5"
        
    def get_current_weather(self, lat, lon):
        """Get current weather for given coordinates"""
        try:
            url = f"{self.base_url}/weather"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'temperature': data['main']['temp'],
                'humidity': data['main']['humidity'],
                'pressure': data['main']['pressure'],
                'description': data['weather'][0]['description'],
                'wind_speed': data['wind']['speed'],
                'wind_direction': data['wind'].get('deg', 0),
                'visibility': data.get('visibility', 0) / 1000,  # Convert to km
                'timestamp': datetime.now().isoformat()
            }
            
        except requests.exceptions.RequestException as e:
            print(f"Weather API error: {e}")
            return self._get_fallback_weather()
    
    def get_forecast(self, lat, lon, days=5):
        """Get weather forecast for given coordinates"""
        try:
            url = f"{self.base_url}/forecast"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            forecast = []
            for item in data['list'][:days * 8]:  # 8 forecasts per day (3-hour intervals)
                forecast.append({
                    'datetime': item['dt_txt'],
                    'temperature': item['main']['temp'],
                    'humidity': item['main']['humidity'],
                    'pressure': item['main']['pressure'],
                    'description': item['weather'][0]['description'],
                    'wind_speed': item['wind']['speed'],
                    'precipitation': item.get('rain', {}).get('3h', 0) + item.get('snow', {}).get('3h', 0)
                })
            
            return forecast
            
        except requests.exceptions.RequestException as e:
            print(f"Weather forecast API error: {e}")
            return self._get_fallback_forecast(days)
    
    def get_historical_weather(self, lat, lon, date):
        """Get historical weather data (requires paid API)"""
        # This would require a paid weather service like WeatherAPI or OpenWeatherMap One Call API
        # For demo purposes, we'll return mock data
        return self._get_fallback_weather()
    
    def _get_fallback_weather(self):
        """Fallback weather data when API is unavailable"""
        return {
            'temperature': 25.0,
            'humidity': 60,
            'pressure': 1013,
            'description': 'clear sky',
            'wind_speed': 5.0,
            'wind_direction': 180,
            'visibility': 10,
            'timestamp': datetime.now().isoformat(),
            'source': 'fallback'
        }
    
    def _get_fallback_forecast(self, days=5):
        """Fallback forecast data when API is unavailable"""
        forecast = []
        base_temp = 25.0
        
        for i in range(days * 8):
            forecast.append({
                'datetime': (datetime.now() + timedelta(hours=i*3)).isoformat(),
                'temperature': base_temp + (i % 24 - 12) * 2,  # Daily temperature variation
                'humidity': 60 + (i % 10 - 5) * 5,
                'pressure': 1013 + (i % 5 - 2) * 2,
                'description': 'partly cloudy',
                'wind_speed': 5.0 + (i % 3 - 1) * 2,
                'precipitation': 0
            })
        
        return forecast

class SoilAPI:
    def __init__(self):
        # Using SoilGrids API (free)
        self.base_url = "https://rest.isric.org/soilgrids/v2.0"
        
    def get_soil_data(self, lat, lon):
        """Get soil data for given coordinates"""
        try:
            # Get soil properties
            properties = ['clay', 'sand', 'silt', 'phh2o', 'soc', 'bdod']
            soil_data = {}
            
            for prop in properties:
                url = f"{self.base_url}/properties/query"
                params = {
                    'lon': lon,
                    'lat': lat,
                    'property': prop,
                    'depth': '0-5cm',
                    'value': 'mean'
                }
                
                response = requests.get(url, params=params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    if 'properties' in data and len(data['properties']) > 0:
                        soil_data[prop] = data['properties'][0]['value']
                    else:
                        soil_data[prop] = self._get_fallback_soil_value(prop)
                else:
                    soil_data[prop] = self._get_fallback_soil_value(prop)
            
            return soil_data
            
        except requests.exceptions.RequestException as e:
            print(f"Soil API error: {e}")
            return self._get_fallback_soil_data()
    
    def _get_fallback_soil_data(self):
        """Fallback soil data when API is unavailable"""
        return {
            'clay': 30.0,  # Clay content %
            'sand': 40.0,  # Sand content %
            'silt': 30.0,  # Silt content %
            'phh2o': 6.5,  # pH
            'soc': 2.0,    # Soil organic carbon %
            'bdod': 1.3    # Bulk density g/cm³
        }
    
    def _get_fallback_soil_value(self, property_name):
        """Get fallback value for specific soil property"""
        fallback_values = {
            'clay': 30.0,
            'sand': 40.0,
            'silt': 30.0,
            'phh2o': 6.5,
            'soc': 2.0,
            'bdod': 1.3
        }
        return fallback_values.get(property_name, 0.0)

class LocationService:
    def __init__(self):
        # Using Nominatim (OpenStreetMap) for geocoding
        self.base_url = "https://nominatim.openstreetmap.org"
        
    def get_coordinates(self, location_name):
        """Get coordinates for a location name"""
        try:
            url = f"{self.base_url}/search"
            params = {
                'q': f"{location_name}, India",
                'format': 'json',
                'limit': 1
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if data:
                return {
                    'lat': float(data[0]['lat']),
                    'lon': float(data[0]['lon']),
                    'display_name': data[0]['display_name']
                }
            else:
                return self._get_fallback_coordinates(location_name)
                
        except requests.exceptions.RequestException as e:
            print(f"Location API error: {e}")
            return self._get_fallback_coordinates(location_name)
    
    def _get_fallback_coordinates(self, location_name):
        """Fallback coordinates for major Indian cities"""
        city_coordinates = {
            'Punjab': {'lat': 30.7333, 'lon': 76.7794},
            'Haryana': {'lat': 29.0588, 'lon': 76.0856},
            'Karnataka': {'lat': 15.3173, 'lon': 75.7139},
            'Maharashtra': {'lat': 19.7515, 'lon': 75.7139},
            'Gujarat': {'lat': 23.0225, 'lon': 72.5714},
            'Tamil Nadu': {'lat': 11.1271, 'lon': 78.6569},
            'West Bengal': {'lat': 22.9868, 'lon': 87.8550},
            'Uttar Pradesh': {'lat': 26.8467, 'lon': 80.9462},
            'Rajasthan': {'lat': 27.0238, 'lon': 74.2179},
            'Madhya Pradesh': {'lat': 22.9734, 'lon': 78.6569}
        }
        
        return city_coordinates.get(location_name, {'lat': 20.5937, 'lon': 78.9629})  # Default to India center

# Example usage
if __name__ == "__main__":
    # Test weather API
    weather_api = WeatherAPI()
    location_service = LocationService()
    soil_api = SoilAPI()
    
    # Get coordinates for Punjab
    coords = location_service.get_coordinates("Punjab")
    print(f"Coordinates for Punjab: {coords}")
    
    # Get current weather
    weather = weather_api.get_current_weather(coords['lat'], coords['lon'])
    print(f"Current weather: {weather}")
    
    # Get soil data
    soil = soil_api.get_soil_data(coords['lat'], coords['lon'])
    print(f"Soil data: {soil}")
    
    # Get forecast
    forecast = weather_api.get_forecast(coords['lat'], coords['lon'], 3)
    print(f"3-day forecast: {len(forecast)} entries")
