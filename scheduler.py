"""
OR-Tools CP-SAT Scheduler for Multi-Project Resource-Constrained Scheduling
"""
import time
from typing import Dict, List, Tuple
from ortools.sat.python import cp_model
import config
from models import Project, WorkOrder, Resource, ScheduleResult


class MultiProjectScheduler:
    """
    Scheduler for multiple projects with renewable resource constraints
    """
    
    def __init__(self, projects: List[Project], resources: Dict[str, Resource]):
        self.projects = projects
        self.resources = resources
        self.model = cp_model.CpModel()
        
        # Scheduling variables
        self.work_order_intervals = {}
        self.work_order_starts = {}
        self.work_order_ends = {}
        self.makespan = None
        
        # Time horizon
        self.horizon = config.TOTAL_WEEKS * config.WORKING_HOURS_PER_WEEK
        
    def build_model(self):
        """Build the CP-SAT model with all constraints"""
        print("Building CP-SAT model...")
        
        # Create interval variables for each work order
        self._create_interval_variables()
        
        # Add precedence constraints (sequence within projects)
        self._add_precedence_constraints()
        
        # Add time window constraints
        self._add_time_window_constraints()
        
        # Add resource capacity constraints
        self._add_resource_constraints()
        
        # Create makespan variable and objective
        self._create_objective()
        
        print(f"Model created with {len(self.work_order_intervals)} work orders")
        
    def _create_interval_variables(self):
        """Create interval variables for each work order"""
        for project in self.projects:
            for wo in project.work_orders:
                suffix = f"_p{project.project_id}_wo{wo.work_order_id}"
                
                # Duration in hours
                duration = wo.hours_required
                
                # Start variable: 0 to horizon - duration
                start_var = self.model.NewIntVar(0, self.horizon - duration, f"start{suffix}")
                
                # End variable: duration to horizon
                end_var = self.model.NewIntVar(duration, self.horizon, f"end{suffix}")
                
                # Interval variable
                interval_var = self.model.NewIntervalVar(
                    start_var, duration, end_var, f"interval{suffix}"
                )
                
                self.work_order_starts[wo.work_order_id] = start_var
                self.work_order_ends[wo.work_order_id] = end_var
                self.work_order_intervals[wo.work_order_id] = interval_var
                
    def _add_precedence_constraints(self):
        """Add precedence constraints for work orders within same project"""
        print("Adding precedence constraints...")
        constraint_count = 0
        
        for project in self.projects:
            if len(project.work_orders) <= 1:
                continue
            
            # Sort work orders by sequence
            sorted_wos = sorted(project.work_orders, key=lambda x: x.sequence)
            
            # Each work order must finish before next one starts
            for i in range(len(sorted_wos) - 1):
                current_wo = sorted_wos[i]
                next_wo = sorted_wos[i + 1]
                
                self.model.Add(
                    self.work_order_ends[current_wo.work_order_id] <=
                    self.work_order_starts[next_wo.work_order_id]
                )
                constraint_count += 1
        
        print(f"Added {constraint_count} precedence constraints")
        
    def _add_time_window_constraints(self):
        """Add time window constraints for each work order"""
        print("Adding time window constraints...")
        constraint_count = 0
        
        for project in self.projects:
            for wo in project.work_orders:
                start_var = self.work_order_starts[wo.work_order_id]
                end_var = self.work_order_ends[wo.work_order_id]
                
                # Convert weeks to hours
                earliest_start_hour = (wo.start_week - 1) * config.WORKING_HOURS_PER_WEEK
                latest_end_hour = wo.end_week * config.WORKING_HOURS_PER_WEEK
                
                # Start must be after earliest start
                self.model.Add(start_var >= earliest_start_hour)
                
                # End must be before latest end
                self.model.Add(end_var <= latest_end_hour)
                
                constraint_count += 2
        
        print(f"Added {constraint_count} time window constraints")
        
    def _add_resource_constraints(self):
        """Add renewable resource capacity constraints"""
        print("Adding resource constraints...")
        
        # Group by resource type
        equipment_resources = ['A1', 'A2']
        technician_resources = ['B1', 'B2', 'B3']
        all_resources = equipment_resources + technician_resources
        
        for resource_name in all_resources:
            if resource_name not in self.resources:
                continue
            
            resource = self.resources[resource_name]
            intervals_for_resource = []
            demands_for_resource = []
            
            # Collect all work orders that use this resource
            for project in self.projects:
                for wo in project.work_orders:
                    demand = wo.resource_requirements.get(resource_name, 0)
                    if demand > 0:
                        intervals_for_resource.append(
                            self.work_order_intervals[wo.work_order_id]
                        )
                        demands_for_resource.append(demand)
            
            # Add cumulative constraint if resource is used
            if intervals_for_resource:
                self.model.AddCumulative(
                    intervals_for_resource,
                    demands_for_resource,
                    resource.capacity
                )
                print(f"  {resource_name}: {len(intervals_for_resource)} tasks, capacity={resource.capacity}")
        
    def _create_objective(self):
        """Create objective function to minimize makespan"""
        # Makespan is the maximum end time of all work orders
        self.makespan = self.model.NewIntVar(0, self.horizon, "makespan")
        
        # Makespan must be >= all end times
        for wo_id, end_var in self.work_order_ends.items():
            self.model.Add(self.makespan >= end_var)
        
        # Minimize makespan
        self.model.Minimize(self.makespan)
        
    def solve(self) -> ScheduleResult:
        """Solve the scheduling problem"""
        print("\nSolving scheduling problem...")
        print(f"Time limit: {config.TIME_LIMIT_SECONDS}s")
        print(f"Search workers: {config.NUM_SEARCH_WORKERS}")
        
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = config.TIME_LIMIT_SECONDS
        solver.parameters.num_search_workers = config.NUM_SEARCH_WORKERS
        solver.parameters.log_search_progress = True
        
        start_time = time.time()
        status = solver.Solve(self.model)
        solve_time = time.time() - start_time
        
        print(f"\nSolver finished in {solve_time:.2f}s")
        print(f"Status: {solver.StatusName(status)}")
        
        # Extract solution
        if status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            self._extract_solution(solver)
            makespan_hours = solver.Value(self.makespan)
            makespan_weeks = makespan_hours / config.WORKING_HOURS_PER_WEEK
            
            print(f"Makespan: {makespan_weeks:.2f} weeks ({makespan_hours} hours)")
            print(f"Objective value: {solver.ObjectiveValue()}")
            
            return ScheduleResult(
                status=solver.StatusName(status),
                objective_value=solver.ObjectiveValue(),
                makespan_weeks=makespan_weeks,
                solve_time_seconds=solve_time,
                projects=self.projects
            )
        else:
            print("No solution found!")
            return ScheduleResult(
                status=solver.StatusName(status),
                objective_value=None,
                makespan_weeks=None,
                solve_time_seconds=solve_time,
                projects=self.projects
            )
    
    def _extract_solution(self, solver: cp_model.CpSolver):
        """Extract solution values and update work order objects"""
        for project in self.projects:
            for wo in project.work_orders:
                start_hours = solver.Value(self.work_order_starts[wo.work_order_id])
                end_hours = solver.Value(self.work_order_ends[wo.work_order_id])
                
                wo.scheduled_start = start_hours
                wo.scheduled_end = end_hours
                wo.start_week_scheduled = start_hours / config.WORKING_HOURS_PER_WEEK + 1
                wo.end_week_scheduled = end_hours / config.WORKING_HOURS_PER_WEEK + 1
                
                print(f"  {wo.project_id} WO{wo.work_order_id}: "
                      f"Week {wo.start_week_scheduled:.1f} - {wo.end_week_scheduled:.1f}")