"""
Data models for project scheduling
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Resource:
    """Represents a renewable resource (equipment or technician)"""
    name: str
    resource_type: str  # 'equipment' or 'technician'
    capacity: int
    
    def __str__(self):
        return f"{self.name} ({self.resource_type}): capacity={self.capacity}"


@dataclass
class TechnicianAssignment:
    """Represents assignment of a specific technician to a work order"""
    technician_id: str
    work_order_id: int
    project_id: str
    start_hour: int
    end_hour: int
    duration_hours: int
    
    def get_start_week(self, hours_per_week: int = 40) -> float:
        """Convert start hour to week number"""
        return self.start_hour / hours_per_week + 1
    
    def get_end_week(self, hours_per_week: int = 40) -> float:
        """Convert end hour to week number"""
        return self.end_hour / hours_per_week + 1


@dataclass
class WorkOrder:
    """Represents a work order (task) within a project"""
    work_order_id: int
    project_id: str
    sequence: int
    hours_required: int
    start_week: int
    end_week: int
    resource_requirements: Dict[str, int]
    
    # Scheduling variables (set after optimization)
    scheduled_start: Optional[int] = None
    scheduled_end: Optional[int] = None
    start_week_scheduled: Optional[int] = None
    end_week_scheduled: Optional[int] = None
    
    # Technician assignments (new)
    technician_assignments: List[TechnicianAssignment] = field(default_factory=list)
    
    def __str__(self):
        return (f"WO{self.work_order_id} ({self.project_id}-{self.sequence}): "
                f"{self.hours_required}h, weeks {self.start_week}-{self.end_week}")
    
    def get_duration_weeks(self, hours_per_week: int) -> float:
        """Calculate duration in weeks based on hours required"""
        return self.hours_required / hours_per_week
    
    def is_scheduled(self) -> bool:
        """Check if work order has been scheduled"""
        return self.scheduled_start is not None
    
    def add_technician_assignment(self, assignment: TechnicianAssignment):
        """Add a technician assignment to this work order"""
        self.technician_assignments.append(assignment)


@dataclass
class Project:
    """Represents a project with multiple work orders"""
    project_id: str
    work_orders: List[WorkOrder] = field(default_factory=list)
    
    def add_work_order(self, work_order: WorkOrder):
        """Add a work order to the project"""
        self.work_orders.append(work_order)
        # Sort by sequence
        self.work_orders.sort(key=lambda wo: wo.sequence)
    
    def get_total_hours(self) -> int:
        """Get total hours required for all work orders in project"""
        return sum(wo.hours_required for wo in self.work_orders)
    
    def get_earliest_start(self) -> int:
        """Get earliest possible start week for the project"""
        return min(wo.start_week for wo in self.work_orders)
    
    def get_latest_end(self) -> int:
        """Get latest possible end week for the project"""
        return max(wo.end_week for wo in self.work_orders)
    
    def __str__(self):
        return f"{self.project_id}: {len(self.work_orders)} work orders, {self.get_total_hours()}h total"


@dataclass
class ScheduleResult:
    """Contains the results of the scheduling optimization"""
    status: str
    objective_value: Optional[float]
    makespan_weeks: Optional[float]
    solve_time_seconds: float
    projects: List[Project]
    
    def is_optimal(self) -> bool:
        """Check if optimal solution was found"""
        return self.status == 'OPTIMAL'
    
    def is_feasible(self) -> bool:
        """Check if feasible solution was found"""
        return self.status in ['OPTIMAL', 'FEASIBLE']
    
    def get_scheduled_work_orders(self) -> List[WorkOrder]:
        """Get all scheduled work orders sorted by start time"""
        work_orders = []
        for project in self.projects:
            work_orders.extend([wo for wo in project.work_orders if wo.is_scheduled()])
        return sorted(work_orders, key=lambda wo: wo.scheduled_start)
    
    def get_project_completion_week(self, project_id: str) -> Optional[float]:
        """Get completion week for a specific project"""
        project = next((p for p in self.projects if p.project_id == project_id), None)
        if not project:
            return None
        
        completed_work_orders = [wo for wo in project.work_orders if wo.is_scheduled()]
        if not completed_work_orders:
            return None
        
        return max(wo.end_week_scheduled for wo in completed_work_orders)
    
    def __str__(self):
        return (f"Schedule Result: {self.status}\n"
                f"Makespan: {self.makespan_weeks:.2f} weeks\n"
                f"Solve time: {self.solve_time_seconds:.2f}s\n"
                f"Projects: {len(self.projects)}")


@dataclass
class ResourceUtilization:
    """Tracks resource utilization over time"""
    resource_name: str
    capacity: int
    utilization_by_week: Dict[int, float] = field(default_factory=dict)
    
    def add_utilization(self, week: int, amount: float):
        """Add utilization for a specific week"""
        if week not in self.utilization_by_week:
            self.utilization_by_week[week] = 0
        self.utilization_by_week[week] += amount
    
    def get_average_utilization(self) -> float:
        """Calculate average utilization percentage"""
        if not self.utilization_by_week:
            return 0.0
        total = sum(self.utilization_by_week.values())
        weeks = len(self.utilization_by_week)
        return (total / (self.capacity * weeks)) * 100 if weeks > 0 else 0.0
    
    def get_peak_utilization(self) -> float:
        """Get peak utilization percentage"""
        if not self.utilization_by_week:
            return 0.0
        peak = max(self.utilization_by_week.values())
        return (peak / self.capacity) * 100