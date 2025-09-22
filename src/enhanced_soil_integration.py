"""
Enhanced Soil Health Integration Module
Integrates comprehensive soil health metrics for improved crop yield predictions
"""

import requests
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class SoilHealthAnalyzer:
    """Advanced soil health analysis and integration"""
    
    def __init__(self):
        self.soil_apis = {
            'soilgrids': 'https://rest.isric.org/soilgrids/v2.0/properties/query',
            'usda': 'https://api.nrcs.usda.gov/soil/health/v1/',
            'local_labs': []  # Custom lab integrations
        }
        self.soil_health_weights = {
            'ph': 0.15,
            'organic_matter': 0.20,
            'nitrogen': 0.15,
            'phosphorus': 0.15,
            'potassium': 0.15,
            'moisture': 0.10,
            'temperature': 0.10
        }
    
    def get_soil_data(self, latitude: float, longitude: float, 
                     depth: str = '0-5cm') -> Dict[str, float]:
        """Get comprehensive soil data for given coordinates"""
        try:
            # SoilGrids API integration
            soil_data = self._fetch_soilgrids_data(latitude, longitude, depth)
            
            # Enhance with local lab data if available
            lab_data = self._fetch_lab_data(latitude, longitude)
            
            # Combine and validate data
            combined_data = self._combine_soil_data(soil_data, lab_data)
            
            return combined_data
            
        except Exception as e:
            logger.error(f"Error fetching soil data: {str(e)}")
            return self._get_default_soil_data()
    
    def _fetch_soilgrids_data(self, lat: float, lon: float, depth: str) -> Dict[str, float]:
        """Fetch data from SoilGrids API"""
        try:
            url = self.soil_apis['soilgrids']
            params = {
                'lon': lon,
                'lat': lat,
                'property': 'phh2o,oc,cec,clay,sand,silt',
                'depth': depth,
                'value': 'mean'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            properties = data.get('properties', {})
            
            return {
                'ph': properties.get('phh2o', 6.5),
                'organic_matter': properties.get('oc', 2.0),
                'cec': properties.get('cec', 15.0),
                'clay': properties.get('clay', 25.0),
                'sand': properties.get('sand', 45.0),
                'silt': properties.get('silt', 30.0)
            }
            
        except Exception as e:
            logger.warning(f"SoilGrids API error: {str(e)}")
            return {}
    
    def _fetch_lab_data(self, lat: float, lon: float) -> Dict[str, float]:
        """Fetch data from local soil testing laboratories"""
        # This would integrate with local lab APIs
        # For now, return empty dict
        return {}
    
    def _combine_soil_data(self, soilgrids_data: Dict, lab_data: Dict) -> Dict[str, float]:
        """Combine and validate soil data from multiple sources"""
        combined = {}
        
        # Use lab data if available, otherwise use SoilGrids
        for key in ['ph', 'organic_matter', 'nitrogen', 'phosphorus', 'potassium']:
            if key in lab_data:
                combined[key] = lab_data[key]
            elif key in soilgrids_data:
                combined[key] = soilgrids_data[key]
            else:
                combined[key] = self._get_default_value(key)
        
        # Add derived metrics
        combined.update(self._calculate_derived_metrics(combined))
        
        return combined
    
    def _calculate_derived_metrics(self, soil_data: Dict[str, float]) -> Dict[str, float]:
        """Calculate derived soil health metrics"""
        ph = soil_data.get('ph', 6.5)
        om = soil_data.get('organic_matter', 2.0)
        
        # Soil health score (0-100)
        ph_score = max(0, 100 - abs(ph - 6.5) * 10)
        om_score = min(100, om * 20)
        
        health_score = (ph_score * 0.4 + om_score * 0.6)
        
        # Nutrient availability
        nutrient_availability = self._calculate_nutrient_availability(soil_data)
        
        # Water holding capacity
        water_capacity = self._calculate_water_capacity(soil_data)
        
        return {
            'soil_health_score': health_score,
            'nutrient_availability': nutrient_availability,
            'water_holding_capacity': water_capacity,
            'drainage_class': self._classify_drainage(soil_data)
        }
    
    def _calculate_nutrient_availability(self, soil_data: Dict[str, float]) -> float:
        """Calculate nutrient availability score"""
        ph = soil_data.get('ph', 6.5)
        
        # Optimal pH for nutrient availability is 6.0-7.0
        if 6.0 <= ph <= 7.0:
            return 100.0
        elif 5.5 <= ph < 6.0 or 7.0 < ph <= 7.5:
            return 80.0
        else:
            return 60.0
    
    def _calculate_water_capacity(self, soil_data: Dict[str, float]) -> float:
        """Calculate water holding capacity"""
        clay = soil_data.get('clay', 25.0)
        om = soil_data.get('organic_matter', 2.0)
        
        # Higher clay and organic matter = higher water capacity
        capacity = (clay * 0.3) + (om * 5.0)
        return min(100.0, capacity)
    
    def _classify_drainage(self, soil_data: Dict[str, float]) -> str:
        """Classify soil drainage"""
        clay = soil_data.get('clay', 25.0)
        
        if clay > 40:
            return 'Poor'
        elif clay > 25:
            return 'Moderate'
        else:
            return 'Good'
    
    def _get_default_value(self, key: str) -> float:
        """Get default values for missing soil data"""
        defaults = {
            'ph': 6.5,
            'organic_matter': 2.0,
            'nitrogen': 50.0,
            'phosphorus': 25.0,
            'potassium': 150.0,
            'moisture': 50.0,
            'temperature': 20.0
        }
        return defaults.get(key, 0.0)
    
    def _get_default_soil_data(self) -> Dict[str, float]:
        """Return default soil data when API fails"""
        return {
            'ph': 6.5,
            'organic_matter': 2.0,
            'nitrogen': 50.0,
            'phosphorus': 25.0,
            'potassium': 150.0,
            'soil_health_score': 70.0,
            'nutrient_availability': 80.0,
            'water_holding_capacity': 60.0,
            'drainage_class': 'Moderate'
        }
    
    def get_soil_recommendations(self, soil_data: Dict[str, float], 
                               crop: str) -> Dict[str, List[str]]:
        """Get soil-specific recommendations for crop"""
        recommendations = {
            'fertilization': [],
            'soil_amendment': [],
            'irrigation': [],
            'ph_adjustment': []
        }
        
        ph = soil_data.get('ph', 6.5)
        om = soil_data.get('organic_matter', 2.0)
        health_score = soil_data.get('soil_health_score', 70.0)
        
        # pH recommendations
        if ph < 6.0:
            recommendations['ph_adjustment'].append(
                "Apply lime to raise soil pH to optimal range (6.0-7.0)"
            )
        elif ph > 7.5:
            recommendations['ph_adjustment'].append(
                "Apply sulfur to lower soil pH to optimal range"
            )
        
        # Organic matter recommendations
        if om < 2.0:
            recommendations['soil_amendment'].append(
                "Add compost or organic matter to improve soil structure"
            )
        
        # Crop-specific recommendations
        crop_recommendations = self._get_crop_specific_recommendations(crop, soil_data)
        recommendations.update(crop_recommendations)
        
        return recommendations
    
    def _get_crop_specific_recommendations(self, crop: str, 
                                         soil_data: Dict[str, float]) -> Dict[str, List[str]]:
        """Get crop-specific soil recommendations"""
        recommendations = {
            'fertilization': [],
            'soil_amendment': [],
            'irrigation': []
        }
        
        # Crop-specific soil requirements
        crop_requirements = {
            'Rice': {'optimal_ph': (5.5, 6.5), 'water_needs': 'high'},
            'Wheat': {'optimal_ph': (6.0, 7.0), 'water_needs': 'medium'},
            'Maize': {'optimal_ph': (6.0, 7.0), 'water_needs': 'medium'},
            'Cotton': {'optimal_ph': (6.0, 8.0), 'water_needs': 'medium'},
            'Sugarcane': {'optimal_ph': (6.0, 7.5), 'water_needs': 'high'}
        }
        
        if crop in crop_requirements:
            req = crop_requirements[crop]
            ph = soil_data.get('ph', 6.5)
            
            if not (req['optimal_ph'][0] <= ph <= req['optimal_ph'][1]):
                recommendations['fertilization'].append(
                    f"Adjust soil pH to {req['optimal_ph'][0]}-{req['optimal_ph'][1]} for optimal {crop} growth"
                )
        
        return recommendations

class IoTSoilMonitor:
    """IoT sensor integration for real-time soil monitoring"""
    
    def __init__(self):
        self.sensor_types = [
            'soil_moisture',
            'soil_temperature',
            'soil_ph',
            'nutrient_sensors',
            'weather_station'
        ]
    
    def get_real_time_data(self, field_id: str) -> Dict[str, float]:
        """Get real-time soil data from IoT sensors"""
        # This would integrate with actual IoT platforms
        # For now, return simulated data
        return {
            'soil_moisture': np.random.uniform(20, 80),
            'soil_temperature': np.random.uniform(15, 35),
            'soil_ph': np.random.uniform(5.5, 8.0),
            'nitrogen_level': np.random.uniform(10, 100),
            'phosphorus_level': np.random.uniform(5, 50),
            'potassium_level': np.random.uniform(50, 300),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_irrigation_recommendation(self, soil_data: Dict[str, float], 
                                   weather_data: Dict[str, float]) -> Dict[str, Any]:
        """Get irrigation recommendations based on soil and weather data"""
        moisture = soil_data.get('soil_moisture', 50)
        temperature = soil_data.get('soil_temperature', 25)
        rainfall = weather_data.get('rainfall_forecast_7d', 0)
        
        if moisture < 30:
            recommendation = "Irrigate immediately - soil moisture critical"
            priority = "high"
        elif moisture < 50 and rainfall < 5:
            recommendation = "Schedule irrigation within 24 hours"
            priority = "medium"
        elif moisture > 80:
            recommendation = "Reduce irrigation - soil moisture high"
            priority = "medium"
        else:
            recommendation = "Soil moisture optimal - no irrigation needed"
            priority = "low"
        
        return {
            'recommendation': recommendation,
            'priority': priority,
            'current_moisture': moisture,
            'optimal_range': (40, 70),
            'next_check': (datetime.now() + timedelta(hours=6)).isoformat()
        }

# Integration with existing ML models
def enhance_crop_data_with_soil(crop_data: pd.DataFrame, 
                              soil_analyzer: SoilHealthAnalyzer) -> pd.DataFrame:
    """Enhance crop data with soil health information"""
    enhanced_data = crop_data.copy()
    
    # Add soil health features
    enhanced_data['soil_health_score'] = 70.0  # Default
    enhanced_data['nutrient_availability'] = 80.0
    enhanced_data['water_holding_capacity'] = 60.0
    
    # For each unique location, fetch soil data
    for idx, row in enhanced_data.iterrows():
        # This would use actual coordinates from the data
        # For now, use default values
        soil_data = soil_analyzer._get_default_soil_data()
        
        enhanced_data.loc[idx, 'soil_health_score'] = soil_data['soil_health_score']
        enhanced_data.loc[idx, 'nutrient_availability'] = soil_data['nutrient_availability']
        enhanced_data.loc[idx, 'water_holding_capacity'] = soil_data['water_holding_capacity']
    
    return enhanced_data

if __name__ == "__main__":
    # Test the soil health analyzer
    analyzer = SoilHealthAnalyzer()
    
    # Test soil data retrieval
    soil_data = analyzer.get_soil_data(28.6139, 77.2090)  # Delhi coordinates
    print("Soil Data:", soil_data)
    
    # Test recommendations
    recommendations = analyzer.get_soil_recommendations(soil_data, 'Rice')
    print("Recommendations:", recommendations)
    
    # Test IoT integration
    iot_monitor = IoTSoilMonitor()
    real_time_data = iot_monitor.get_real_time_data('field_001')
    print("Real-time Data:", real_time_data)
