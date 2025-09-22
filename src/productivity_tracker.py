"""
Productivity Tracking and Validation Module
Tracks and validates the 10% productivity increase target
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import logging
from datetime import datetime, timedelta
from dataclasses import dataclass
import json
import sqlite3
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class ProductivityMetrics:
    """Productivity metrics data structure"""
    farmer_id: str
    crop: str
    season: str
    year: int
    area_hectares: float
    yield_per_hectare: float
    total_production: float
    input_costs: float
    revenue: float
    profit: float
    water_usage: float
    fertilizer_usage: float
    pesticide_usage: float
    labor_hours: float
    timestamp: str

@dataclass
class BaselineMetrics:
    """Baseline metrics for comparison"""
    farmer_id: str
    crop: str
    season: str
    avg_yield_per_hectare: float
    avg_input_costs: float
    avg_revenue: float
    avg_profit: float
    avg_water_usage: float
    avg_fertilizer_usage: float
    avg_pesticide_usage: float
    avg_labor_hours: float
    data_points: int
    confidence_level: float

class ProductivityTracker:
    """Track and validate productivity improvements"""
    
    def __init__(self, db_path: str = "data/productivity_tracker.db"):
        self.db_path = db_path
        self.init_database()
        
    def init_database(self):
        """Initialize SQLite database for tracking"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS productivity_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_id TEXT NOT NULL,
                crop TEXT NOT NULL,
                season TEXT NOT NULL,
                year INTEGER NOT NULL,
                area_hectares REAL NOT NULL,
                yield_per_hectare REAL NOT NULL,
                total_production REAL NOT NULL,
                input_costs REAL NOT NULL,
                revenue REAL NOT NULL,
                profit REAL NOT NULL,
                water_usage REAL NOT NULL,
                fertilizer_usage REAL NOT NULL,
                pesticide_usage REAL NOT NULL,
                labor_hours REAL NOT NULL,
                timestamp TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS baseline_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_id TEXT NOT NULL,
                crop TEXT NOT NULL,
                season TEXT NOT NULL,
                avg_yield_per_hectare REAL NOT NULL,
                avg_input_costs REAL NOT NULL,
                avg_revenue REAL NOT NULL,
                avg_profit REAL NOT NULL,
                avg_water_usage REAL NOT NULL,
                avg_fertilizer_usage REAL NOT NULL,
                avg_pesticide_usage REAL NOT NULL,
                avg_labor_hours REAL NOT NULL,
                data_points INTEGER NOT NULL,
                confidence_level REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS recommendations_used (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_id TEXT NOT NULL,
                crop TEXT NOT NULL,
                season TEXT NOT NULL,
                year INTEGER NOT NULL,
                recommendation_type TEXT NOT NULL,
                recommendation_details TEXT NOT NULL,
                implemented BOOLEAN NOT NULL,
                impact_score REAL,
                timestamp TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def record_productivity_metrics(self, metrics: ProductivityMetrics):
        """Record productivity metrics for a farmer"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO productivity_metrics 
            (farmer_id, crop, season, year, area_hectares, yield_per_hectare, 
             total_production, input_costs, revenue, profit, water_usage, 
             fertilizer_usage, pesticide_usage, labor_hours, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            metrics.farmer_id, metrics.crop, metrics.season, metrics.year,
            metrics.area_hectares, metrics.yield_per_hectare, metrics.total_production,
            metrics.input_costs, metrics.revenue, metrics.profit, metrics.water_usage,
            metrics.fertilizer_usage, metrics.pesticide_usage, metrics.labor_hours,
            metrics.timestamp
        ))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Recorded productivity metrics for farmer {metrics.farmer_id}")
    
    def calculate_baseline_metrics(self, farmer_id: str, crop: str, 
                                 season: str, years_back: int = 3) -> BaselineMetrics:
        """Calculate baseline metrics from historical data"""
        conn = sqlite3.connect(self.db_path)
        
        # Get historical data
        query = '''
            SELECT * FROM productivity_metrics 
            WHERE farmer_id = ? AND crop = ? AND season = ?
            ORDER BY year DESC LIMIT ?
        '''
        
        df = pd.read_sql_query(query, conn, params=(farmer_id, crop, season, years_back))
        conn.close()
        
        if df.empty:
            # Return default baseline if no historical data
            return self._get_default_baseline(farmer_id, crop, season)
        
        # Calculate averages
        baseline = BaselineMetrics(
            farmer_id=farmer_id,
            crop=crop,
            season=season,
            avg_yield_per_hectare=df['yield_per_hectare'].mean(),
            avg_input_costs=df['input_costs'].mean(),
            avg_revenue=df['revenue'].mean(),
            avg_profit=df['profit'].mean(),
            avg_water_usage=df['water_usage'].mean(),
            avg_fertilizer_usage=df['fertilizer_usage'].mean(),
            avg_pesticide_usage=df['pesticide_usage'].mean(),
            avg_labor_hours=df['labor_hours'].mean(),
            data_points=len(df),
            confidence_level=self._calculate_confidence_level(len(df))
        )
        
        return baseline
    
    def calculate_productivity_improvement(self, farmer_id: str, crop: str, 
                                         season: str, year: int) -> Dict[str, Any]:
        """Calculate productivity improvement compared to baseline"""
        
        # Get current year metrics
        conn = sqlite3.connect(self.db_path)
        current_query = '''
            SELECT * FROM productivity_metrics 
            WHERE farmer_id = ? AND crop = ? AND season = ? AND year = ?
        '''
        current_df = pd.read_sql_query(current_query, conn, 
                                     params=(farmer_id, crop, season, year))
        conn.close()
        
        if current_df.empty:
            return {'error': 'No data found for current year'}
        
        current_metrics = current_df.iloc[0]
        
        # Get baseline metrics
        baseline = self.calculate_baseline_metrics(farmer_id, crop, season)
        
        # Calculate improvements
        improvements = {
            'yield_improvement': self._calculate_percentage_change(
                baseline.avg_yield_per_hectare, current_metrics['yield_per_hectare']
            ),
            'profit_improvement': self._calculate_percentage_change(
                baseline.avg_profit, current_metrics['profit']
            ),
            'cost_reduction': self._calculate_percentage_change(
                baseline.avg_input_costs, current_metrics['input_costs']
            ),
            'water_efficiency': self._calculate_percentage_change(
                baseline.avg_water_usage, current_metrics['water_usage']
            ),
            'fertilizer_efficiency': self._calculate_percentage_change(
                baseline.avg_fertilizer_usage, current_metrics['fertilizer_usage']
            ),
            'pesticide_efficiency': self._calculate_percentage_change(
                baseline.avg_pesticide_usage, current_metrics['pesticide_usage']
            ),
            'labor_efficiency': self._calculate_percentage_change(
                baseline.avg_labor_hours, current_metrics['labor_hours']
            )
        }
        
        # Calculate overall productivity score
        improvements['overall_productivity_score'] = self._calculate_overall_score(improvements)
        
        # Add metadata
        improvements.update({
            'farmer_id': farmer_id,
            'crop': crop,
            'season': season,
            'year': year,
            'baseline_data_points': baseline.data_points,
            'confidence_level': baseline.confidence_level,
            'target_achieved': improvements['overall_productivity_score'] >= 10.0,
            'timestamp': datetime.now().isoformat()
        })
        
        return improvements
    
    def _calculate_percentage_change(self, baseline: float, current: float) -> float:
        """Calculate percentage change from baseline"""
        if baseline == 0:
            return 0.0
        return ((current - baseline) / baseline) * 100
    
    def _calculate_overall_score(self, improvements: Dict[str, float]) -> float:
        """Calculate overall productivity score"""
        weights = {
            'yield_improvement': 0.4,
            'profit_improvement': 0.3,
            'cost_reduction': 0.15,
            'water_efficiency': 0.05,
            'fertilizer_efficiency': 0.05,
            'pesticide_efficiency': 0.03,
            'labor_efficiency': 0.02
        }
        
        weighted_score = sum(
            improvements[key] * weights[key] 
            for key in weights if key in improvements
        )
        
        return weighted_score
    
    def _calculate_confidence_level(self, data_points: int) -> float:
        """Calculate confidence level based on data points"""
        if data_points >= 5:
            return 0.9
        elif data_points >= 3:
            return 0.7
        elif data_points >= 2:
            return 0.5
        else:
            return 0.3
    
    def _get_default_baseline(self, farmer_id: str, crop: str, season: str) -> BaselineMetrics:
        """Get default baseline when no historical data available"""
        # Use industry averages as default baseline
        industry_averages = {
            'Rice': {'yield': 3.5, 'costs': 50000, 'revenue': 70000, 'profit': 20000},
            'Wheat': {'yield': 2.8, 'costs': 40000, 'revenue': 56000, 'profit': 16000},
            'Maize': {'yield': 3.0, 'costs': 45000, 'revenue': 60000, 'profit': 15000}
        }
        
        defaults = industry_averages.get(crop, {
            'yield': 2.5, 'costs': 40000, 'revenue': 50000, 'profit': 10000
        })
        
        return BaselineMetrics(
            farmer_id=farmer_id,
            crop=crop,
            season=season,
            avg_yield_per_hectare=defaults['yield'],
            avg_input_costs=defaults['costs'],
            avg_revenue=defaults['revenue'],
            avg_profit=defaults['profit'],
            avg_water_usage=1000.0,
            avg_fertilizer_usage=100.0,
            avg_pesticide_usage=10.0,
            avg_labor_hours=200.0,
            data_points=0,
            confidence_level=0.3
        )
    
    def get_farmer_dashboard_data(self, farmer_id: str) -> Dict[str, Any]:
        """Get comprehensive dashboard data for a farmer"""
        conn = sqlite3.connect(self.db_path)
        
        # Get all metrics for farmer
        query = '''
            SELECT * FROM productivity_metrics 
            WHERE farmer_id = ? 
            ORDER BY year DESC, season DESC
        '''
        df = pd.read_sql_query(query, conn, params=(farmer_id,))
        conn.close()
        
        if df.empty:
            return {'error': 'No data found for farmer'}
        
        # Calculate summary statistics
        summary = {
            'total_seasons': len(df),
            'crops_grown': df['crop'].nunique(),
            'avg_yield_per_hectare': df['yield_per_hectare'].mean(),
            'total_production': df['total_production'].sum(),
            'total_revenue': df['revenue'].sum(),
            'total_profit': df['profit'].sum(),
            'avg_profit_margin': (df['profit'] / df['revenue'] * 100).mean()
        }
        
        # Calculate improvements by crop
        improvements_by_crop = {}
        for crop in df['crop'].unique():
            crop_data = df[df['crop'] == crop]
            if len(crop_data) > 1:
                latest_yield = crop_data.iloc[0]['yield_per_hectare']
                baseline_yield = crop_data.iloc[1:]['yield_per_hectare'].mean()
                improvement = ((latest_yield - baseline_yield) / baseline_yield) * 100
                improvements_by_crop[crop] = improvement
        
        # Get recent recommendations
        conn = sqlite3.connect(self.db_path)
        rec_query = '''
            SELECT * FROM recommendations_used 
            WHERE farmer_id = ? 
            ORDER BY created_at DESC LIMIT 10
        '''
        recommendations_df = pd.read_sql_query(rec_query, conn, params=(farmer_id,))
        conn.close()
        
        return {
            'summary': summary,
            'improvements_by_crop': improvements_by_crop,
            'recent_recommendations': recommendations_df.to_dict('records'),
            'target_achievement': self._calculate_target_achievement(summary),
            'timestamp': datetime.now().isoformat()
        }
    
    def _calculate_target_achievement(self, summary: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate target achievement status"""
        avg_yield = summary['avg_yield_per_hectare']
        avg_profit_margin = summary['avg_profit_margin']
        
        # Industry benchmarks
        industry_benchmarks = {
            'yield_target': 3.0,  # tons per hectare
            'profit_margin_target': 25.0  # percentage
        }
        
        yield_achievement = (avg_yield / industry_benchmarks['yield_target']) * 100
        profit_achievement = (avg_profit_margin / industry_benchmarks['profit_margin_target']) * 100
        
        return {
            'yield_target_achievement': min(100, yield_achievement),
            'profit_target_achievement': min(100, profit_achievement),
            'overall_target_achievement': (yield_achievement + profit_achievement) / 2,
            'target_met': (yield_achievement + profit_achievement) / 2 >= 100
        }
    
    def record_recommendation_usage(self, farmer_id: str, crop: str, season: str, 
                                  year: int, recommendation_type: str, 
                                  recommendation_details: str, implemented: bool,
                                  impact_score: float = None):
        """Record when a farmer uses a recommendation"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO recommendations_used 
            (farmer_id, crop, season, year, recommendation_type, recommendation_details, 
             implemented, impact_score, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            farmer_id, crop, season, year, recommendation_type, recommendation_details,
            implemented, impact_score, datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def get_aggregate_statistics(self) -> Dict[str, Any]:
        """Get aggregate statistics across all farmers"""
        conn = sqlite3.connect(self.db_path)
        
        # Get all metrics
        df = pd.read_sql_query('SELECT * FROM productivity_metrics', conn)
        conn.close()
        
        if df.empty:
            return {'error': 'No data available'}
        
        # Calculate aggregate statistics
        stats = {
            'total_farmers': df['farmer_id'].nunique(),
            'total_seasons': len(df),
            'total_crops': df['crop'].nunique(),
            'avg_yield_per_hectare': df['yield_per_hectare'].mean(),
            'total_production': df['total_production'].sum(),
            'total_revenue': df['revenue'].sum(),
            'total_profit': df['profit'].sum(),
            'avg_profit_margin': (df['profit'] / df['revenue'] * 100).mean(),
            'water_savings': self._calculate_resource_savings(df, 'water_usage'),
            'fertilizer_savings': self._calculate_resource_savings(df, 'fertilizer_usage'),
            'pesticide_savings': self._calculate_resource_savings(df, 'pesticide_usage')
        }
        
        # Calculate productivity improvements
        improvements = self._calculate_aggregate_improvements(df)
        stats.update(improvements)
        
        return stats
    
    def _calculate_resource_savings(self, df: pd.DataFrame, resource: str) -> float:
        """Calculate resource savings compared to industry average"""
        industry_averages = {
            'water_usage': 1200.0,  # liters per hectare
            'fertilizer_usage': 120.0,  # kg per hectare
            'pesticide_usage': 15.0  # kg per hectare
        }
        
        avg_usage = df[resource].mean()
        industry_avg = industry_averages[resource]
        
        if industry_avg > 0:
            return ((industry_avg - avg_usage) / industry_avg) * 100
        return 0.0
    
    def _calculate_aggregate_improvements(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate aggregate productivity improvements"""
        # Group by farmer and crop to calculate improvements
        improvements = []
        
        for farmer_id in df['farmer_id'].unique():
            farmer_data = df[df['farmer_id'] == farmer_id]
            for crop in farmer_data['crop'].unique():
                crop_data = farmer_data[farmer_data['crop'] == crop]
                if len(crop_data) > 1:
                    latest_yield = crop_data.iloc[0]['yield_per_hectare']
                    baseline_yield = crop_data.iloc[1:]['yield_per_hectare'].mean()
                    if baseline_yield > 0:
                        improvement = ((latest_yield - baseline_yield) / baseline_yield) * 100
                        improvements.append(improvement)
        
        if improvements:
            return {
                'avg_productivity_improvement': np.mean(improvements),
                'median_productivity_improvement': np.median(improvements),
                'farmers_exceeding_10_percent': sum(1 for x in improvements if x >= 10.0),
                'total_improvements_calculated': len(improvements)
            }
        else:
            return {
                'avg_productivity_improvement': 0.0,
                'median_productivity_improvement': 0.0,
                'farmers_exceeding_10_percent': 0,
                'total_improvements_calculated': 0
            }

# Integration with existing recommendation engine
def track_recommendation_impact(recommendation_engine, productivity_tracker, 
                              farmer_id: str, crop: str, season: str, year: int):
    """Track the impact of recommendations on productivity"""
    
    # Get recommendations for the farmer
    recommendations = recommendation_engine.get_recommendations(
        crop, 1200, 80, 5, 2.5  # Example parameters
    )
    
    # Record each recommendation
    for rec_type, rec_list in recommendations.items():
        if isinstance(rec_list, list):
            for rec_detail in rec_list:
                productivity_tracker.record_recommendation_usage(
                    farmer_id, crop, season, year, rec_type, rec_detail, True
                )

if __name__ == "__main__":
    # Test the productivity tracker
    tracker = ProductivityTracker()
    
    # Create sample metrics
    sample_metrics = ProductivityMetrics(
        farmer_id="farmer_001",
        crop="Rice",
        season="Kharif",
        year=2024,
        area_hectares=2.0,
        yield_per_hectare=4.2,
        total_production=8.4,
        input_costs=45000,
        revenue=84000,
        profit=39000,
        water_usage=800,
        fertilizer_usage=90,
        pesticide_usage=8,
        labor_hours=150,
        timestamp=datetime.now().isoformat()
    )
    
    # Record metrics
    tracker.record_productivity_metrics(sample_metrics)
    
    # Calculate improvements
    improvements = tracker.calculate_productivity_improvement(
        "farmer_001", "Rice", "Kharif", 2024
    )
    print("Productivity Improvements:", improvements)
    
    # Get dashboard data
    dashboard = tracker.get_farmer_dashboard_data("farmer_001")
    print("Dashboard Data:", dashboard)
    
    # Get aggregate statistics
    stats = tracker.get_aggregate_statistics()
    print("Aggregate Statistics:", stats)
