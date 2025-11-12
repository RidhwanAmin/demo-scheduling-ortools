"""
Configuration file for resource-constrained multi-project scheduling
"""

# Resource Capacities (Renewable Resources)
EQUIPMENT_CAPACITY = {
    'A1': 4,  # Maximum number of A1 equipment units available
    'A2': 4,  # Maximum number of A2 equipment units available
}

TECHNICIAN_CAPACITY = {
    'B1': 8,  # Maximum number of B1 technicians available
    'B2': 8,  # Maximum number of B2 technicians available
    'B3': 8,  # Maximum number of B3 technicians available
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
RESOURCE_UTILIZATION_HTML = 'resource_utilization.html'