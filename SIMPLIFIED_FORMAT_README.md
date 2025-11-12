# Simplified Single-Column Technician Assignment System

## Summary of Changes

The system has been updated to use a **simplified single-column format** for technician requirements.

### What Changed:

#### 1. **Data Format** (`data.py`)
**Before:**
```python
'B1': 1, 'B2': 2, 'B3': 0  # Multiple columns, confusing
```

**After:**
```python
'B': 3  # Single column = total technicians needed
```

#### 2. **How It Works Now:**

1. **Data specifies total manpower** - Each work order has a single `'B'` field indicating how many technicians are needed
   - Example: `'B': 3` means "this task needs 3 technicians"

2. **Any technician can be assigned** - The scheduler picks from the pool of 22 individual technicians (B1-B22)
   - They are **interchangeable** - any tech can work on any task

3. **One technician, one task at a time** - Each technician can only work on one task at a time
   - No overlapping assignments
   - Tasks can be **interchangeably switched** between technicians

4. **Example assignments:**
   ```
   P2 WO2 needs 3 technicians → Assigned: B6, B8, B17
   P5 WO6 needs 5 technicians → Assigned: B3, B6, B13, B15, B17
   ```

### Key Features:

✅ **Simpler data format** - One column (`B`) instead of three (B1, B2, B3)
✅ **Flexible assignment** - Any technician can do any task
✅ **Optimal scheduling** - Solver finds best assignment to minimize makespan
✅ **Individual tracking** - Each technician's complete schedule is tracked
✅ **Visual Gantt chart** - See exactly who is working on what and when

### Files Modified:

1. **`data.py`** - Changed from `B1, B2, B3` columns to single `B` column
2. **`main.py`** - Updated to read the new `B` column
3. **`scheduler_v2.py`** - Simplified technician demand calculation
4. **`config.py`** - Updated TECHNICIAN_CAPACITY for compatibility

### Example from Latest Run:

```
Status: OPTIMAL
Solve Time: 0.03 seconds
Makespan: 4.60 weeks
37/37 work orders scheduled

Sample Assignments:
  P1 WO1: B6, B8      (needs 2 technicians)
  P2 WO2: B6, B8, B17 (needs 3 technicians)
  P5 WO6: B3, B6, B13, B15, B17 (needs 5 technicians)
```

### How to Use:

1. **Specify manpower in data.py:**
   ```python
   {'project': 'P1', 'work_order': 1, 'B': 2}  # Needs 2 techs
   ```

2. **Run the scheduler:**
   ```bash
   python main.py
   ```

3. **View results:**
   - `output/technician_gantt_chart.html` - See each technician's schedule
   - `output/gantt_chart.html` - See project timelines
   - `output/schedule_results.csv` - Detailed results

### Benefits:

🎯 **Clearer requirements** - "Need 3 technicians" is more intuitive than "B1:1, B2:2, B3:0"
🔄 **Maximum flexibility** - Technicians are fully interchangeable
⚡ **Faster solving** - Simpler constraints = faster optimization
📊 **Better visibility** - See exactly who does what in the Gantt chart
