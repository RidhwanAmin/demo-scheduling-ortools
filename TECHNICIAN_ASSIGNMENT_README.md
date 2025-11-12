# Individual Technician Assignment System

## Overview
This scheduling system now tracks **individual technicians** with unique IDs (B1, B2, B3, ..., B22) where each technician works 8 hours per day (40 hours per week). The system assigns specific technicians to specific tasks and generates a detailed Gantt chart showing each technician's schedule.

## Key Features

### 1. Individual Technician Modeling
- **22 individual technicians** (B1 through B22)
- Each technician has **40 hours per week capacity** (8 hours/day × 5 days)
- Technicians can be **interchangeably assigned** to tasks requiring technician resources
- The system automatically determines optimal assignments

### 2. Assignment Tracking
- Each work order tracks which specific technicians are assigned
- Assignment data includes:
  - Technician ID
  - Start and end times
  - Duration
  - Associated project and work order

### 3. Visualizations

#### Project Gantt Chart (`gantt_chart.html`)
Shows all work orders grouped by project, colored by project ID.

#### **Technician Gantt Chart** (`technician_gantt_chart.html`) - NEW!
- **One row per technician** showing their complete schedule
- Shows which project/task each technician is working on
- Color-coded by project for easy identification
- Visualizes task transitions and idle time for each technician

#### Resource Utilization Chart (`resource_utilization.html`)
Shows equipment utilization over time.

## Configuration

### Technicians Configuration (`config.py`)
```python
HOURS_PER_DAY = 8
HOURS_PER_WEEK = 40

TECHNICIANS = {
    'B1': {'capacity_per_week': 40},
    'B2': {'capacity_per_week': 40},
    # ... up to B22
}
```

### How It Works

1. **Work Order Requirements**: Original data format uses B1, B2, B3 as skill/resource requirements
2. **Technician Pool**: 22 individual technicians (B1-B22) can be assigned to any work requiring technicians
3. **Assignment Logic**: 
   - If a work order needs 3 technicians, the system assigns 3 specific individuals
   - Technicians cannot work on overlapping tasks
   - Assignments respect time windows and precedence constraints

## Example Assignment Output

```
Extracting technician assignments:
  P1 WO1: B10, B13
  P2 WO2: B3, B5, B7
  P3 WO3: B10, B20, B21
  P4 WO5: B1, B20
  ...
```

This shows:
- Project P1, Work Order 1 is assigned to technicians B10 and B13
- Project P2, Work Order 2 is assigned to technicians B3, B5, and B7
- etc.

## Files Modified

1. **config.py**: Added individual technician definitions
2. **models.py**: Added `TechnicianAssignment` data class
3. **scheduler_v2.py**: New scheduler with individual technician assignment logic
4. **visualizer.py**: Added `create_technician_gantt_chart()` method
5. **main.py**: Updated to use new scheduler and generate technician Gantt chart

## Viewing Results

After running the scheduler, open these files in your browser:

1. **`output/technician_gantt_chart.html`** - See each technician's schedule
2. **`output/gantt_chart.html`** - See project-focused view
3. **`output/resource_utilization.html`** - See equipment usage over time
4. **`output/schedule_results.csv`** - Detailed CSV results

## Optimization Features

The system uses Google OR-Tools CP-SAT solver with:
- Individual technician assignment variables
- No-overlap constraints per technician
- Exact technician count matching per work order
- Equipment capacity constraints
- Time window constraints
- Project precedence constraints

## Benefits

✅ **Complete visibility** into each technician's workload
✅ **Optimal assignments** that minimize overall makespan
✅ **Flexible scheduling** - technicians can work on any project
✅ **Conflict-free** schedules - no technician double-booked
✅ **Easy to adjust** capacity by adding/removing technicians in config
