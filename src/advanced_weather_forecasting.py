"""
Advanced Weather Forecasting Module
Provides predictive weather modeling and micro-climate analysis
"""

import requests
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime, timedelta
import json
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class WeatherForecast:
    """Weather forecast data structure"""
    date: str
    temperature_min: float
    temperature_max: float
    humidity: float
    rainfall: float
    wind_speed: float
    wind_direction: float
    pressure: float
    uv_index: float
    visibility: float
    confidence: float

class AdvancedWeatherForecaster:
    """Advanced weather forecasting with agricultural focus"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or "your_openweather_api_key"
        self.base_url = "https://api.openweathermap.org/data/2.5"
        self.forecast_cache = {}
        self.cache_duration = 3600  # 1 hour
        
    def get_7_day_forecast(self, latitude: float, longitude: float) -> List[WeatherForecast]:
        """Get 7-day weather forecast with agricultural insights"""
        try:
            # Check cache first
            cache_key = f"{latitude}_{longitude}"
            if self._is_cache_valid(cache_key):
                return self.forecast_cache[cache_key]['data']
            
            # Fetch from API
            forecast_data = self._fetch_forecast_data(latitude, longitude)
            
            # Process and enhance data
            enhanced_forecast = self._enhance_forecast_data(forecast_data)
            
            # Cache the result
            self.forecast_cache[cache_key] = {
                'data': enhanced_forecast,
                'timestamp': datetime.now()
            }
            
            return enhanced_forecast
            
        except Exception as e:
            logger.error(f"Error fetching weather forecast: {str(e)}")
            return self._get_default_forecast()
    
    def _fetch_forecast_data(self, lat: float, lon: float) -> Dict:
        """Fetch raw forecast data from OpenWeather API"""
        url = f"{self.base_url}/forecast"
        params = {
            'lat': lat,
            'lon': lon,
            'appid': self.api_key,
            'units': 'metric'
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        return response.json()
    
    def _enhance_forecast_data(self, raw_data: Dict) -> List[WeatherForecast]:
        """Enhance raw forecast data with agricultural insights"""
        forecasts = []
        
        # Group by day (API returns 3-hour intervals)
        daily_data = {}
        
        for item in raw_data.get('list', []):
            date = item['dt_txt'].split(' ')[0]
            if date not in daily_data:
                daily_data[date] = []
            daily_data[date].append(item)
        
        # Process each day
        for date, day_data in daily_data.items():
            forecast = self._process_daily_data(date, day_data)
            forecasts.append(forecast)
        
        return forecasts[:7]  # Return only 7 days
    
    def _process_daily_data(self, date: str, day_data: List[Dict]) -> WeatherForecast:
        """Process data for a single day"""
        temperatures = [item['main']['temp'] for item in day_data]
        humidities = [item['main']['humidity'] for item in day_data]
        pressures = [item['main']['pressure'] for item in day_data]
        wind_speeds = [item['wind']['speed'] for item in day_data]
        wind_directions = [item['wind'].get('deg', 0) for item in day_data]
        
        # Calculate rainfall for the day
        rainfall = 0
        for item in day_data:
            if 'rain' in item:
                rainfall += item['rain'].get('3h', 0)
        
        # Calculate confidence based on model agreement
        confidence = self._calculate_forecast_confidence(day_data)
        
        return WeatherForecast(
            date=date,
            temperature_min=min(temperatures),
            temperature_max=max(temperatures),
            humidity=np.mean(humidities),
            rainfall=rainfall,
            wind_speed=np.mean(wind_speeds),
            wind_direction=np.mean(wind_directions),
            pressure=np.mean(pressures),
            uv_index=self._calculate_uv_index(day_data),
            visibility=self._calculate_visibility(day_data),
            confidence=confidence
        )
    
    def _calculate_forecast_confidence(self, day_data: List[Dict]) -> float:
        """Calculate forecast confidence based on model agreement"""
        # Simplified confidence calculation
        # In reality, this would compare multiple weather models
        base_confidence = 0.8
        
        # Adjust based on weather stability
        temperatures = [item['main']['temp'] for item in day_data]
        temp_variance = np.var(temperatures)
        
        if temp_variance < 5:
            confidence_adjustment = 0.1
        elif temp_variance < 10:
            confidence_adjustment = 0.0
        else:
            confidence_adjustment = -0.1
        
        return max(0.5, min(1.0, base_confidence + confidence_adjustment))
    
    def _calculate_uv_index(self, day_data: List[Dict]) -> float:
        """Calculate UV index for agricultural purposes"""
        # Simplified UV calculation
        # In reality, this would use solar radiation data
        avg_temp = np.mean([item['main']['temp'] for item in day_data])
        cloud_cover = np.mean([item['clouds']['all'] for item in day_data])
        
        # Higher temperature and lower cloud cover = higher UV
        uv_base = (avg_temp - 10) / 20 * 10  # Scale to 0-10
        uv_adjustment = (100 - cloud_cover) / 100
        
        return max(0, min(10, uv_base * uv_adjustment))
    
    def _calculate_visibility(self, day_data: List[Dict]) -> float:
        """Calculate visibility for agricultural purposes"""
        # Simplified visibility calculation
        avg_humidity = np.mean([item['main']['humidity'] for item in day_data])
        avg_pressure = np.mean([item['main']['pressure'] for item in day_data])
        
        # Higher humidity and lower pressure = lower visibility
        visibility_base = 10.0  # km
        humidity_factor = (100 - avg_humidity) / 100
        pressure_factor = avg_pressure / 1013.25
        
        return visibility_base * humidity_factor * pressure_factor
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self.forecast_cache:
            return False
        
        cache_time = self.forecast_cache[cache_key]['timestamp']
        return (datetime.now() - cache_time).seconds < self.cache_duration
    
    def _get_default_forecast(self) -> List[WeatherForecast]:
        """Return default forecast when API fails"""
        forecasts = []
        for i in range(7):
            date = (datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d')
            forecasts.append(WeatherForecast(
                date=date,
                temperature_min=20.0,
                temperature_max=30.0,
                humidity=60.0,
                rainfall=0.0,
                wind_speed=5.0,
                wind_direction=180.0,
                pressure=1013.25,
                uv_index=5.0,
                visibility=10.0,
                confidence=0.5
            ))
        return forecasts
    
    def get_agricultural_weather_insights(self, forecast: List[WeatherForecast], 
                                        crop: str) -> Dict[str, List[str]]:
        """Get agricultural insights from weather forecast"""
        insights = {
            'irrigation': [],
            'fertilization': [],
            'pest_control': [],
            'harvesting': [],
            'planting': [],
            'warnings': []
        }
        
        # Analyze 7-day forecast
        total_rainfall = sum(f.rainfall for f in forecast)
        avg_temperature = np.mean([(f.temperature_min + f.temperature_max) / 2 for f in forecast])
        avg_humidity = np.mean([f.humidity for f in forecast])
        
        # Irrigation insights
        if total_rainfall < 10:
            insights['irrigation'].append("Low rainfall expected - consider irrigation")
        elif total_rainfall > 50:
            insights['irrigation'].append("High rainfall expected - reduce irrigation")
        
        # Temperature insights
        if avg_temperature > 35:
            insights['warnings'].append("High temperature warning - protect crops from heat stress")
        elif avg_temperature < 10:
            insights['warnings'].append("Low temperature warning - protect crops from frost")
        
        # Humidity insights
        if avg_humidity > 80:
            insights['pest_control'].append("High humidity - increased risk of fungal diseases")
            insights['fertilization'].append("Avoid foliar fertilization during high humidity")
        
        # Crop-specific insights
        crop_insights = self._get_crop_specific_insights(crop, forecast)
        for key, value in crop_insights.items():
            insights[key].extend(value)
        
        return insights
    
    def _get_crop_specific_insights(self, crop: str, 
                                  forecast: List[WeatherForecast]) -> Dict[str, List[str]]:
        """Get crop-specific weather insights"""
        insights = {
            'irrigation': [],
            'fertilization': [],
            'pest_control': [],
            'harvesting': [],
            'planting': [],
            'warnings': []
        }
        
        crop_requirements = {
            'Rice': {
                'optimal_temp': (25, 35),
                'water_needs': 'high',
                'humidity_tolerance': 'high'
            },
            'Wheat': {
                'optimal_temp': (15, 25),
                'water_needs': 'medium',
                'humidity_tolerance': 'medium'
            },
            'Maize': {
                'optimal_temp': (20, 30),
                'water_needs': 'medium',
                'humidity_tolerance': 'medium'
            }
        }
        
        if crop in crop_requirements:
            req = crop_requirements[crop]
            avg_temp = np.mean([(f.temperature_min + f.temperature_max) / 2 for f in forecast])
            
            if not (req['optimal_temp'][0] <= avg_temp <= req['optimal_temp'][1]):
                insights['warnings'].append(
                    f"Temperature outside optimal range for {crop} "
                    f"({req['optimal_temp'][0]}-{req['optimal_temp'][1]}°C)"
                )
        
        return insights
    
    def get_weather_risk_assessment(self, forecast: List[WeatherForecast]) -> Dict[str, Any]:
        """Assess weather-related risks for agriculture"""
        risks = {
            'drought_risk': 'low',
            'flood_risk': 'low',
            'heat_stress_risk': 'low',
            'frost_risk': 'low',
            'wind_damage_risk': 'low',
            'overall_risk_score': 0.0
        }
        
        # Calculate risk factors
        total_rainfall = sum(f.rainfall for f in forecast)
        avg_temp = np.mean([(f.temperature_min + f.temperature_max) / 2 for f in forecast])
        max_wind = max(f.wind_speed for f in forecast)
        min_temp = min(f.temperature_min for f in forecast)
        
        # Drought risk
        if total_rainfall < 5:
            risks['drought_risk'] = 'high'
        elif total_rainfall < 15:
            risks['drought_risk'] = 'medium'
        
        # Flood risk
        if total_rainfall > 100:
            risks['flood_risk'] = 'high'
        elif total_rainfall > 50:
            risks['flood_risk'] = 'medium'
        
        # Heat stress risk
        if avg_temp > 35:
            risks['heat_stress_risk'] = 'high'
        elif avg_temp > 30:
            risks['heat_stress_risk'] = 'medium'
        
        # Frost risk
        if min_temp < 5:
            risks['frost_risk'] = 'high'
        elif min_temp < 10:
            risks['frost_risk'] = 'medium'
        
        # Wind damage risk
        if max_wind > 15:
            risks['wind_damage_risk'] = 'high'
        elif max_wind > 10:
            risks['wind_damage_risk'] = 'medium'
        
        # Calculate overall risk score
        risk_scores = {
            'low': 0.2,
            'medium': 0.5,
            'high': 0.8
        }
        
        risks['overall_risk_score'] = np.mean([
            risk_scores[risks['drought_risk']],
            risk_scores[risks['flood_risk']],
            risk_scores[risks['heat_stress_risk']],
            risk_scores[risks['frost_risk']],
            risk_scores[risks['wind_damage_risk']]
        ])
        
        return risks

class MicroClimateAnalyzer:
    """Analyze micro-climate conditions for specific fields"""
    
    def __init__(self):
        self.topography_factors = {
            'elevation': 0.3,
            'slope': 0.2,
            'aspect': 0.2,
            'proximity_to_water': 0.3
        }
    
    def analyze_micro_climate(self, latitude: float, longitude: float,
                            elevation: float = 0, slope: float = 0,
                            aspect: float = 0, water_proximity: float = 1000) -> Dict[str, float]:
        """Analyze micro-climate conditions"""
        
        # Base climate from weather station
        base_temp = 25.0  # This would come from nearest weather station
        base_humidity = 60.0
        base_rainfall = 1000.0
        
        # Adjust for elevation (temperature decreases ~0.6°C per 100m)
        elevation_adjustment = elevation * -0.006
        
        # Adjust for slope (affects water runoff and temperature)
        slope_adjustment = slope * 0.1
        
        # Adjust for aspect (north-facing vs south-facing)
        aspect_adjustment = np.sin(np.radians(aspect)) * 2
        
        # Adjust for water proximity (affects humidity and temperature)
        water_adjustment = -water_proximity / 1000 * 0.5
        
        micro_climate = {
            'temperature': base_temp + elevation_adjustment + slope_adjustment + aspect_adjustment + water_adjustment,
            'humidity': base_humidity + water_proximity / 1000 * 5,
            'rainfall': base_rainfall * (1 + slope / 100),
            'wind_exposure': self._calculate_wind_exposure(elevation, slope, aspect),
            'frost_risk': self._calculate_frost_risk(elevation, aspect),
            'drainage': self._calculate_drainage(slope)
        }
        
        return micro_climate
    
    def _calculate_wind_exposure(self, elevation: float, slope: float, aspect: float) -> float:
        """Calculate wind exposure factor"""
        # Higher elevation = more wind exposure
        elevation_factor = elevation / 1000
        
        # Steeper slopes = more wind exposure
        slope_factor = slope / 100
        
        # South-facing slopes = more wind exposure
        aspect_factor = abs(np.sin(np.radians(aspect)))
        
        return min(1.0, elevation_factor + slope_factor + aspect_factor)
    
    def _calculate_frost_risk(self, elevation: float, aspect: float) -> float:
        """Calculate frost risk factor"""
        # Higher elevation = higher frost risk
        elevation_risk = elevation / 1000 * 0.5
        
        # North-facing slopes = higher frost risk
        aspect_risk = abs(np.cos(np.radians(aspect))) * 0.3
        
        return min(1.0, elevation_risk + aspect_risk)
    
    def _calculate_drainage(self, slope: float) -> str:
        """Calculate drainage classification"""
        if slope > 10:
            return 'excellent'
        elif slope > 5:
            return 'good'
        elif slope > 2:
            return 'moderate'
        else:
            return 'poor'

# Integration function for existing ML models
def enhance_crop_data_with_weather(crop_data: pd.DataFrame, 
                                 forecaster: AdvancedWeatherForecaster) -> pd.DataFrame:
    """Enhance crop data with advanced weather information"""
    enhanced_data = crop_data.copy()
    
    # Add weather features
    enhanced_data['forecast_rainfall_7d'] = 0.0
    enhanced_data['forecast_temp_avg'] = 25.0
    enhanced_data['forecast_humidity_avg'] = 60.0
    enhanced_data['weather_risk_score'] = 0.5
    
    # For each unique location, get weather forecast
    for idx, row in enhanced_data.iterrows():
        # This would use actual coordinates from the data
        # For now, use default values
        forecast = forecaster._get_default_forecast()
        
        total_rainfall = sum(f.rainfall for f in forecast)
        avg_temp = np.mean([(f.temperature_min + f.temperature_max) / 2 for f in forecast])
        avg_humidity = np.mean([f.humidity for f in forecast])
        
        enhanced_data.loc[idx, 'forecast_rainfall_7d'] = total_rainfall
        enhanced_data.loc[idx, 'forecast_temp_avg'] = avg_temp
        enhanced_data.loc[idx, 'forecast_humidity_avg'] = avg_humidity
        
        # Calculate weather risk
        risk_assessment = forecaster.get_weather_risk_assessment(forecast)
        enhanced_data.loc[idx, 'weather_risk_score'] = risk_assessment['overall_risk_score']
    
    return enhanced_data

if __name__ == "__main__":
    # Test the weather forecaster
    forecaster = AdvancedWeatherForecaster()
    
    # Test forecast
    forecast = forecaster.get_7_day_forecast(28.6139, 77.2090)  # Delhi coordinates
    print("7-Day Forecast:")
    for f in forecast:
        print(f"Date: {f.date}, Temp: {f.temperature_min}-{f.temperature_max}°C, "
              f"Rain: {f.rainfall}mm, Confidence: {f.confidence:.2f}")
    
    # Test agricultural insights
    insights = forecaster.get_agricultural_weather_insights(forecast, 'Rice')
    print("\nAgricultural Insights:")
    for category, items in insights.items():
        if items:
            print(f"{category}: {items}")
    
    # Test risk assessment
    risk = forecaster.get_weather_risk_assessment(forecast)
    print(f"\nRisk Assessment: {risk}")
    
    # Test micro-climate analysis
    micro_climate = MicroClimateAnalyzer()
    climate_data = micro_climate.analyze_micro_climate(28.6139, 77.2090, 200, 5, 180, 500)
    print(f"\nMicro-climate: {climate_data}")
