"""
OR-Tools CP-SAT Scheduler with Individual Technician Assignment
This version assigns specific technicians to tasks rather than using resource pools
"""
import time
from typing import Dict, List, Tuple
from ortools.sat.python import cp_model
import config
from models import Project, WorkOrder, Resource, ScheduleResult, TechnicianAssignment


class IndividualTechnicianScheduler:
    """
    Scheduler that assigns individual technicians to work orders
    """
    
    def __init__(self, projects: List[Project], resources: Dict[str, Resource], 
                 technicians: Dict[str, Dict]):
        self.projects = projects
        self.resources = resources  # Equipment resources (A1, A2)
        self.technicians = technicians  # Individual technicians (B1, B2, B3, ...)
        self.model = cp_model.CpModel()
        
        # Scheduling variables
        self.work_order_intervals = {}
        self.work_order_starts = {}
        self.work_order_ends = {}
        self.makespan = None
        
        # Technician assignment variables
        self.technician_work_assignments = {}  # (tech_id, wo_id) -> interval_var
        self.technician_assigned = {}  # (tech_id, wo_id) -> bool_var (1 if assigned)
        
        # Time horizon
        self.horizon = config.TOTAL_WEEKS * config.WORKING_HOURS_PER_WEEK
        
    def build_model(self):
        """Build the CP-SAT model with all constraints"""
        print("Building CP-SAT model with individual technician assignments...")
        
        # Create interval variables for each work order
        self._create_interval_variables()
        
        # Create technician assignment variables
        self._create_technician_assignment_variables()
        
        # Add precedence constraints (sequence within projects)
        self._add_precedence_constraints()
        
        # Add time window constraints
        self._add_time_window_constraints()
        
        # Add equipment resource capacity constraints
        self._add_equipment_constraints()
        
        # Add technician assignment constraints
        self._add_technician_constraints()
        
        # Create makespan variable and objective
        self._create_objective()
        
        print(f"Model created with {len(self.work_order_intervals)} work orders")
        print(f"  {len(self.technicians)} individual technicians")
        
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
    
    def _create_technician_assignment_variables(self):
        """Create variables for assigning technicians to work orders"""
        print("Creating technician assignment variables...")
        
        for project in self.projects:
            for wo in project.work_orders:
                # Get total technician demand (single 'B' column)
                total_tech_demand = wo.resource_requirements.get('B', 0)
                
                if total_tech_demand == 0:
                    continue
                
                # For each technician, create assignment variables
                for tech_id in self.technicians.keys():
                    suffix = f"_tech{tech_id}_wo{wo.work_order_id}"
                    
                    # Boolean: is this technician assigned to this work order?
                    assigned_var = self.model.NewBoolVar(f"assigned{suffix}")
                    self.technician_assigned[(tech_id, wo.work_order_id)] = assigned_var
                    
                    # Optional interval: only exists if technician is assigned
                    # Duration matches the work order duration
                    duration = wo.hours_required
                    start_var = self.work_order_starts[wo.work_order_id]
                    end_var = self.work_order_ends[wo.work_order_id]
                    
                    # Create interval that's active only when assigned
                    interval_var = self.model.NewOptionalIntervalVar(
                        start_var, duration, end_var, assigned_var, f"tech_interval{suffix}"
                    )
                    self.technician_work_assignments[(tech_id, wo.work_order_id)] = interval_var
        
        print(f"  Created assignment variables for {len(self.technician_assigned)} (tech, work order) pairs")
    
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
        
        print(f"  Added {constraint_count} precedence constraints")
        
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
        
        print(f"  Added {constraint_count} time window constraints")
        
    def _add_equipment_constraints(self):
        """Add equipment resource capacity constraints (A1, A2)"""
        print("Adding equipment constraints...")
        
        equipment_resources = ['A1', 'A2']
        
        for resource_name in equipment_resources:
            if resource_name not in self.resources:
                continue
            
            resource = self.resources[resource_name]
            intervals_for_resource = []
            demands_for_resource = []
            
            # Collect all work orders that use this equipment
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
    
    def _add_technician_constraints(self):
        """Add constraints for individual technician assignments"""
        print("Adding technician assignment constraints...")
        
        # Constraint 1: Each work order must have exactly the required number of technicians
        for project in self.projects:
            for wo in project.work_orders:
                # Get total technician demand (single 'B' column)
                total_tech_demand = wo.resource_requirements.get('B', 0)
                
                if total_tech_demand == 0:
                    continue
                
                # Sum of assigned technicians must equal demand
                assigned_techs = []
                for tech_id in self.technicians.keys():
                    if (tech_id, wo.work_order_id) in self.technician_assigned:
                        assigned_techs.append(
                            self.technician_assigned[(tech_id, wo.work_order_id)]
                        )
                
                if assigned_techs:
                    self.model.Add(sum(assigned_techs) == total_tech_demand)
        
        # Constraint 2: Each technician can only work on one task at a time (no overlaps)
        for tech_id in self.technicians.keys():
            tech_intervals = []
            
            for project in self.projects:
                for wo in project.work_orders:
                    if (tech_id, wo.work_order_id) in self.technician_work_assignments:
                        tech_intervals.append(
                            self.technician_work_assignments[(tech_id, wo.work_order_id)]
                        )
            
            if tech_intervals:
                # No two intervals can overlap for the same technician
                self.model.AddNoOverlap(tech_intervals)
        
        print(f"  Added assignment constraints for {len(self.technicians)} technicians")
        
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
        print("\nExtracting work order schedules:")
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
        
        # Extract technician assignments
        print("\nExtracting technician assignments:")
        for project in self.projects:
            for wo in project.work_orders:
                assigned_techs = []
                
                for tech_id in self.technicians.keys():
                    if (tech_id, wo.work_order_id) in self.technician_assigned:
                        is_assigned = solver.Value(
                            self.technician_assigned[(tech_id, wo.work_order_id)]
                        )
                        
                        if is_assigned:
                            # Create assignment record
                            assignment = TechnicianAssignment(
                                technician_id=tech_id,
                                work_order_id=wo.work_order_id,
                                project_id=wo.project_id,
                                start_hour=wo.scheduled_start,
                                end_hour=wo.scheduled_end,
                                duration_hours=wo.hours_required
                            )
                            wo.add_technician_assignment(assignment)
                            assigned_techs.append(tech_id)
                
                if assigned_techs:
                    print(f"  {wo.project_id} WO{wo.work_order_id}: {', '.join(assigned_techs)}")
