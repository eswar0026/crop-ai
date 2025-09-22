#!/usr/bin/env python3
"""
CropAI Production Monitoring Script
Monitors system performance, model accuracy, and user analytics
"""

import os
import sys
import json
import time
import logging
import argparse
from datetime import datetime, timedelta
from typing import Dict, List, Any
import requests
import psutil
import redis
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

# Add src to path
sys.path.append('src')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ProductionMonitor:
    """Production monitoring and analytics system"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379/0", 
                 app_url: str = "http://localhost:5000"):
        self.redis = redis.from_url(redis_url)
        self.app_url = app_url
        self.monitoring_data = []
        
    def collect_system_metrics(self) -> Dict[str, Any]:
        """Collect system performance metrics"""
        try:
            # CPU metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            
            # Memory metrics
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            # Disk metrics
            disk = psutil.disk_usage('/')
            
            # Network metrics
            network = psutil.net_io_counters()
            
            # Process metrics
            process = psutil.Process()
            
            metrics = {
                'timestamp': datetime.now().isoformat(),
                'cpu': {
                    'percent': cpu_percent,
                    'count': cpu_count,
                    'frequency': cpu_freq.current if cpu_freq else None,
                    'load_avg': os.getloadavg() if hasattr(os, 'getloadavg') else None
                },
                'memory': {
                    'total': memory.total,
                    'available': memory.available,
                    'percent': memory.percent,
                    'used': memory.used,
                    'swap_total': swap.total,
                    'swap_used': swap.used,
                    'swap_percent': swap.percent
                },
                'disk': {
                    'total': disk.total,
                    'used': disk.used,
                    'free': disk.free,
                    'percent': disk.percent
                },
                'network': {
                    'bytes_sent': network.bytes_sent,
                    'bytes_recv': network.bytes_recv,
                    'packets_sent': network.packets_sent,
                    'packets_recv': network.packets_recv
                },
                'process': {
                    'pid': process.pid,
                    'memory_percent': process.memory_percent(),
                    'cpu_percent': process.cpu_percent(),
                    'num_threads': process.num_threads(),
                    'create_time': process.create_time()
                }
            }
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error collecting system metrics: {str(e)}")
            return {}
    
    def collect_application_metrics(self) -> Dict[str, Any]:
        """Collect application-specific metrics"""
        try:
            # Get metrics from Redis
            requests_total = int(self.redis.get('requests:total') or 0)
            requests_success = int(self.redis.get('requests:success') or 0)
            requests_error = int(self.redis.get('requests:error') or 0)
            
            # Get response times
            response_times = [float(x) for x in self.redis.lrange('response_times', 0, -1)]
            
            # Get endpoint-specific metrics
            endpoint_metrics = {}
            for key in self.redis.scan_iter(match='requests:*'):
                if key != b'requests:total' and key != b'requests:success' and key != b'requests:error':
                    endpoint = key.decode().replace('requests:', '')
                    count = int(self.redis.get(key) or 0)
                    endpoint_metrics[endpoint] = count
            
            # Calculate success rate
            success_rate = (requests_success / requests_total * 100) if requests_total > 0 else 0
            
            # Calculate average response time
            avg_response_time = sum(response_times) / len(response_times) if response_times else 0
            
            # Get vision analysis metrics
            vision_analyses = int(self.redis.get('vision:analyses') or 0)
            vision_errors = int(self.redis.get('vision:errors') or 0)
            
            metrics = {
                'timestamp': datetime.now().isoformat(),
                'requests': {
                    'total': requests_total,
                    'success': requests_success,
                    'error': requests_error,
                    'success_rate': success_rate
                },
                'performance': {
                    'avg_response_time': avg_response_time,
                    'response_times': response_times[-100:] if response_times else [],  # Last 100
                    'endpoints': endpoint_metrics
                },
                'vision': {
                    'analyses': vision_analyses,
                    'errors': vision_errors,
                    'success_rate': ((vision_analyses - vision_errors) / vision_analyses * 100) if vision_analyses > 0 else 0
                }
            }
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error collecting application metrics: {str(e)}")
            return {}
    
    def check_health_endpoints(self) -> Dict[str, Any]:
        """Check health of various endpoints"""
        try:
            health_checks = {}
            
            # Main health endpoint
            try:
                response = requests.get(f"{self.app_url}/health", timeout=10)
                health_checks['main_app'] = {
                    'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                    'response_time': response.elapsed.total_seconds(),
                    'status_code': response.status_code
                }
            except Exception as e:
                health_checks['main_app'] = {
                    'status': 'unhealthy',
                    'error': str(e)
                }
            
            # Vision API health
            try:
                response = requests.get(f"{self.app_url}/api/vision/supported-crops", timeout=10)
                health_checks['vision_api'] = {
                    'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                    'response_time': response.elapsed.total_seconds(),
                    'status_code': response.status_code
                }
            except Exception as e:
                health_checks['vision_api'] = {
                    'status': 'unhealthy',
                    'error': str(e)
                }
            
            # Database health (if available)
            try:
                response = requests.get(f"{self.app_url}/api/health/database", timeout=5)
                health_checks['database'] = {
                    'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                    'response_time': response.elapsed.total_seconds()
                }
            except Exception as e:
                health_checks['database'] = {
                    'status': 'unhealthy',
                    'error': str(e)
                }
            
            return {
                'timestamp': datetime.now().isoformat(),
                'checks': health_checks,
                'overall_status': 'healthy' if all(
                    check['status'] == 'healthy' for check in health_checks.values()
                ) else 'unhealthy'
            }
            
        except Exception as e:
            logger.error(f"Error checking health endpoints: {str(e)}")
            return {}
    
    def analyze_model_performance(self) -> Dict[str, Any]:
        """Analyze model performance and accuracy"""
        try:
            # Get model performance data from Redis
            model_metrics = {}
            
            for model_name in ['crop_classifier', 'health_assessor', 'pest_detector', 'disease_detector']:
                # Get predictions count
                predictions_key = f'model:{model_name}:predictions'
                predictions = int(self.redis.get(predictions_key) or 0)
                
                # Get accuracy data
                accuracy_key = f'model:{model_name}:accuracy'
                accuracy_data = self.redis.get(accuracy_key)
                accuracy = float(accuracy_data) if accuracy_data else 0.0
                
                # Get confidence scores
                confidence_key = f'model:{model_name}:confidence'
                confidence_scores = [float(x) for x in self.redis.lrange(confidence_key, 0, -1)]
                
                model_metrics[model_name] = {
                    'predictions': predictions,
                    'accuracy': accuracy,
                    'avg_confidence': sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0,
                    'confidence_scores': confidence_scores[-100:] if confidence_scores else []  # Last 100
                }
            
            return {
                'timestamp': datetime.now().isoformat(),
                'models': model_metrics
            }
            
        except Exception as e:
            logger.error(f"Error analyzing model performance: {str(e)}")
            return {}
    
    def generate_alerts(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate alerts based on metrics"""
        alerts = []
        
        # System alerts
        if metrics.get('system', {}).get('cpu_percent', 0) > 90:
            alerts.append({
                'type': 'warning',
                'component': 'system',
                'message': f"High CPU usage: {metrics['system']['cpu_percent']:.1f}%",
                'timestamp': datetime.now().isoformat()
            })
        
        if metrics.get('system', {}).get('memory_percent', 0) > 90:
            alerts.append({
                'type': 'warning',
                'component': 'system',
                'message': f"High memory usage: {metrics['system']['memory_percent']:.1f}%",
                'timestamp': datetime.now().isoformat()
            })
        
        if metrics.get('system', {}).get('disk_percent', 0) > 90:
            alerts.append({
                'type': 'critical',
                'component': 'system',
                'message': f"High disk usage: {metrics['system']['disk_percent']:.1f}%",
                'timestamp': datetime.now().isoformat()
            })
        
        # Application alerts
        if metrics.get('application', {}).get('requests', {}).get('success_rate', 100) < 95:
            alerts.append({
                'type': 'warning',
                'component': 'application',
                'message': f"Low success rate: {metrics['application']['requests']['success_rate']:.1f}%",
                'timestamp': datetime.now().isoformat()
            })
        
        if metrics.get('application', {}).get('performance', {}).get('avg_response_time', 0) > 5.0:
            alerts.append({
                'type': 'warning',
                'component': 'application',
                'message': f"High response time: {metrics['application']['performance']['avg_response_time']:.2f}s",
                'timestamp': datetime.now().isoformat()
            })
        
        # Vision API alerts
        if metrics.get('application', {}).get('vision', {}).get('success_rate', 100) < 90:
            alerts.append({
                'type': 'warning',
                'component': 'vision_api',
                'message': f"Low vision API success rate: {metrics['application']['vision']['success_rate']:.1f}%",
                'timestamp': datetime.now().isoformat()
            })
        
        return alerts
    
    def save_metrics(self, metrics: Dict[str, Any]):
        """Save metrics to file and Redis"""
        try:
            # Save to file
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            metrics_file = f"logs/metrics_{timestamp}.json"
            
            os.makedirs('logs', exist_ok=True)
            with open(metrics_file, 'w') as f:
                json.dump(metrics, f, indent=2)
            
            # Save to Redis for real-time access
            self.redis.setex('metrics:latest', 3600, json.dumps(metrics))  # 1 hour TTL
            
            # Add to time series
            self.redis.lpush('metrics:timeseries', json.dumps(metrics))
            self.redis.ltrim('metrics:timeseries', 0, 1000)  # Keep last 1000 entries
            
            logger.info(f"Metrics saved to {metrics_file}")
            
        except Exception as e:
            logger.error(f"Error saving metrics: {str(e)}")
    
    def generate_report(self, hours: int = 24) -> Dict[str, Any]:
        """Generate monitoring report for specified hours"""
        try:
            # Get metrics from time series
            timeseries_data = []
            for entry in self.redis.lrange('metrics:timeseries', 0, -1):
                try:
                    data = json.loads(entry)
                    timeseries_data.append(data)
                except:
                    continue
            
            # Filter by time range
            cutoff_time = datetime.now() - timedelta(hours=hours)
            filtered_data = [
                data for data in timeseries_data
                if datetime.fromisoformat(data.get('timestamp', '')) > cutoff_time
            ]
            
            if not filtered_data:
                return {'error': 'No data available for the specified time range'}
            
            # Generate summary statistics
            report = {
                'period': f"Last {hours} hours",
                'data_points': len(filtered_data),
                'generated_at': datetime.now().isoformat()
            }
            
            # System metrics summary
            cpu_values = [d.get('system', {}).get('cpu_percent', 0) for d in filtered_data]
            memory_values = [d.get('system', {}).get('memory_percent', 0) for d in filtered_data]
            
            report['system'] = {
                'cpu': {
                    'avg': sum(cpu_values) / len(cpu_values) if cpu_values else 0,
                    'max': max(cpu_values) if cpu_values else 0,
                    'min': min(cpu_values) if cpu_values else 0
                },
                'memory': {
                    'avg': sum(memory_values) / len(memory_values) if memory_values else 0,
                    'max': max(memory_values) if memory_values else 0,
                    'min': min(memory_values) if memory_values else 0
                }
            }
            
            # Application metrics summary
            success_rates = [d.get('application', {}).get('requests', {}).get('success_rate', 100) for d in filtered_data]
            response_times = [d.get('application', {}).get('performance', {}).get('avg_response_time', 0) for d in filtered_data]
            
            report['application'] = {
                'success_rate': {
                    'avg': sum(success_rates) / len(success_rates) if success_rates else 0,
                    'min': min(success_rates) if success_rates else 0
                },
                'response_time': {
                    'avg': sum(response_times) / len(response_times) if response_times else 0,
                    'max': max(response_times) if response_times else 0
                }
            }
            
            return report
            
        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
            return {'error': str(e)}
    
    def create_dashboard_data(self) -> Dict[str, Any]:
        """Create data for monitoring dashboard"""
        try:
            # Get latest metrics
            latest_metrics = self.redis.get('metrics:latest')
            if latest_metrics:
                latest_data = json.loads(latest_metrics)
            else:
                latest_data = {}
            
            # Get health status
            health_data = self.check_health_endpoints()
            
            # Get model performance
            model_data = self.analyze_model_performance()
            
            # Generate alerts
            alerts = self.generate_alerts(latest_data)
            
            dashboard_data = {
                'timestamp': datetime.now().isoformat(),
                'system': latest_data.get('system', {}),
                'application': latest_data.get('application', {}),
                'health': health_data,
                'models': model_data,
                'alerts': alerts
            }
            
            return dashboard_data
            
        except Exception as e:
            logger.error(f"Error creating dashboard data: {str(e)}")
            return {'error': str(e)}
    
    def run_monitoring_cycle(self):
        """Run a complete monitoring cycle"""
        logger.info("Starting monitoring cycle...")
        
        try:
            # Collect all metrics
            system_metrics = self.collect_system_metrics()
            app_metrics = self.collect_application_metrics()
            health_metrics = self.check_health_endpoints()
            model_metrics = self.analyze_model_performance()
            
            # Combine metrics
            combined_metrics = {
                'timestamp': datetime.now().isoformat(),
                'system': system_metrics,
                'application': app_metrics,
                'health': health_metrics,
                'models': model_metrics
            }
            
            # Generate alerts
            alerts = self.generate_alerts(combined_metrics)
            combined_metrics['alerts'] = alerts
            
            # Save metrics
            self.save_metrics(combined_metrics)
            
            # Log alerts
            for alert in alerts:
                if alert['type'] == 'critical':
                    logger.critical(f"CRITICAL: {alert['message']}")
                elif alert['type'] == 'warning':
                    logger.warning(f"WARNING: {alert['message']}")
            
            logger.info("Monitoring cycle completed")
            return combined_metrics
            
        except Exception as e:
            logger.error(f"Error in monitoring cycle: {str(e)}")
            return {}

def main():
    """Main monitoring function"""
    parser = argparse.ArgumentParser(description='CropAI Production Monitor')
    parser.add_argument('--redis-url', type=str, default='redis://localhost:6379/0',
                       help='Redis URL for metrics storage')
    parser.add_argument('--app-url', type=str, default='http://localhost:5000',
                       help='Application URL for health checks')
    parser.add_argument('--interval', type=int, default=60,
                       help='Monitoring interval in seconds')
    parser.add_argument('--report-hours', type=int, default=24,
                       help='Hours of data for report generation')
    parser.add_argument('--generate-report', action='store_true',
                       help='Generate monitoring report')
    parser.add_argument('--dashboard', action='store_true',
                       help='Generate dashboard data')
    parser.add_argument('--continuous', action='store_true',
                       help='Run continuous monitoring')
    
    args = parser.parse_args()
    
    # Create monitor
    monitor = ProductionMonitor(args.redis_url, args.app_url)
    
    if args.generate_report:
        report = monitor.generate_report(args.report_hours)
        print(json.dumps(report, indent=2))
        return
    
    if args.dashboard:
        dashboard_data = monitor.create_dashboard_data()
        print(json.dumps(dashboard_data, indent=2))
        return
    
    if args.continuous:
        logger.info(f"Starting continuous monitoring (interval: {args.interval}s)")
        try:
            while True:
                monitor.run_monitoring_cycle()
                time.sleep(args.interval)
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
    else:
        # Single monitoring cycle
        monitor.run_monitoring_cycle()

if __name__ == "__main__":
    main()
