"""
Configuration file for resource-constrained multi-project scheduling
"""

# Resource Capacities (Renewable Resources)
EQUIPMENT_CAPACITY = {
    'A1': 4,  # Maximum number of A1 equipment units available
    'A2': 4,  # Maximum number of A2 equipment units available
}

# Individual Technicians (each works 8 hours per day, 40 hours per week)
# Each technician ID (B1, B2, B3, etc.) represents a unique person
HOURS_PER_DAY = 8
HOURS_PER_WEEK = 40

TECHNICIANS = {
    'B1': {'capacity_per_week': 40},
    'B2': {'capacity_per_week': 40},
    'B3': {'capacity_per_week': 40},
    'B4': {'capacity_per_week': 40},
    'B5': {'capacity_per_week': 40},
    'B6': {'capacity_per_week': 40},
    'B7': {'capacity_per_week': 40},
    'B8': {'capacity_per_week': 40},
    'B9': {'capacity_per_week': 40},
    'B10': {'capacity_per_week': 40} 
}

# Legacy capacity - kept for compatibility (not used in new single-column format)
TECHNICIAN_CAPACITY = {
    'B': 10,  # Total number of technicians available
}

# Time Configuration
WORKING_HOURS_PER_WEEK = 40  # Standard working hours per week
TOTAL_WEEKS = 6  # Planning horizon (weeks 1-5, plus buffer)

# Optimization Parameters
TIME_LIMIT_SECONDS = 300  # 5 minutes time limit for solver
NUM_SEARCH_WORKERS = 8  # Parallel search workers

# Objective Weights
WEIGHT_MAKESPAN = 1.0
WEIGHT_RESOURCE_BALANCE = 0.1

# Visualization Settings
GANTT_CHART_HEIGHT = 800
GANTT_CHART_WIDTH = 1400

# Output Settings
OUTPUT_DIR = 'output'
RESULTS_FILE = 'schedule_results.csv'
GANTT_HTML = 'gantt_chart.html'
TECHNICIAN_GANTT_HTML = 'technician_gantt_chart.html'
RESOURCE_UTILIZATION_HTML = 'resource_utilization.html'