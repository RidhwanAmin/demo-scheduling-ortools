"""
Main execution script for multi-project scheduling optimization
"""
import os
import pandas as pd
from typing import Dict, List
import config
import data
from models import Project, WorkOrder, Resource
from scheduler_v2 import IndividualTechnicianScheduler
from visualizer import ScheduleVisualizer


def load_data() -> tuple[List[Project], Dict[str, Resource], Dict[str, Dict]]:
    """Load project data and create data structures"""
    print("Loading project data...")
    
    # Create equipment resources
    resources = {}
    for equip_name, capacity in config.EQUIPMENT_CAPACITY.items():
        resources[equip_name] = Resource(
            name=equip_name,
            resource_type='equipment',
            capacity=capacity
        )
    
    # Load individual technicians
    technicians = config.TECHNICIANS
    
    # Create legacy resource objects for backward compatibility
    for tech_name, capacity in config.TECHNICIAN_CAPACITY.items():
        resources[tech_name] = Resource(
            name=tech_name,
            resource_type='technician',
            capacity=capacity
        )
    
    print(f"\nResources loaded:")
    for resource in resources.values():
        print(f"  {resource}")
    
    print(f"\nIndividual Technicians: {len(technicians)}")
    print(f"  Technicians: {', '.join(list(technicians.keys())[:10])}{'...' if len(technicians) > 10 else ''}")
    
    # Create projects and work orders
    projects_dict = {}
    project_data = data.get_project_data()
    
    for wo_data in project_data:
        project_id = wo_data['project']
        
        # Create project if doesn't exist
        if project_id not in projects_dict:
            projects_dict[project_id] = Project(project_id=project_id)
        
        # Create work order
        resource_requirements = {
            'A1': wo_data['A1'],
            'A2': wo_data['A2'],
            'B': wo_data.get('B', 0)  # Total technician requirement
        }
        
        work_order = WorkOrder(
            work_order_id=wo_data['work_order'],
            project_id=project_id,
            sequence=wo_data['sequence'],
            hours_required=wo_data['hours_required'],
            start_week=wo_data['start_week'],
            end_week=wo_data['end_week'],
            resource_requirements=resource_requirements
        )
        
        projects_dict[project_id].add_work_order(work_order)
    
    projects = list(projects_dict.values())
    
    print(f"\nProjects loaded: {len(projects)}")
    total_work_orders = sum(len(p.work_orders) for p in projects)
    total_hours = sum(p.get_total_hours() for p in projects)
    print(f"Total work orders: {total_work_orders}")
    print(f"Total hours: {total_hours}")
    
    return projects, resources, technicians


def save_results(result, visualizer):
    """Save scheduling results to files"""
    # Create output directory
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    
    print(f"\nSaving results to {config.OUTPUT_DIR}/...")
    
    # Save summary table
    summary_df = visualizer.create_summary_table()
    if summary_df is not None:
        csv_path = os.path.join(config.OUTPUT_DIR, config.RESULTS_FILE)
        summary_df.to_csv(csv_path, index=False)
        print(f"  Schedule saved to: {csv_path}")
    
    # Save Gantt chart
    gantt_path = os.path.join(config.OUTPUT_DIR, config.GANTT_HTML)
    visualizer.create_gantt_chart(save_path=gantt_path)
    
    # Save technician Gantt chart
    tech_gantt_path = os.path.join(config.OUTPUT_DIR, config.TECHNICIAN_GANTT_HTML)
    visualizer.create_technician_gantt_chart(save_path=tech_gantt_path)
    
    # Save resource utilization
    util_path = os.path.join(config.OUTPUT_DIR, config.RESOURCE_UTILIZATION_HTML)
    visualizer.create_resource_utilization_chart(save_path=util_path)


def print_summary(result):
    """Print summary statistics"""
    print("\n" + "=" * 70)
    print("SCHEDULING SUMMARY")
    print("=" * 70)
    print(f"Status: {result.status}")
    print(f"Solve Time: {result.solve_time_seconds:.2f} seconds")
    
    if result.is_feasible():
        print(f"Makespan: {result.makespan_weeks:.2f} weeks")
        print(f"Total Projects: {len(result.projects)}")
        
        scheduled_count = len(result.get_scheduled_work_orders())
        total_count = sum(len(p.work_orders) for p in result.projects)
        print(f"Scheduled Work Orders: {scheduled_count}/{total_count}")
        
        # Project completion times
        print("\nProject Completion Times:")
        for project in sorted(result.projects, key=lambda p: p.project_id):
            completion = result.get_project_completion_week(project.project_id)
            if completion:
                print(f"  {project.project_id}: Week {completion:.2f}")
    else:
        print("\nNo feasible solution found!")
        print("Consider:")
        print("  - Increasing resource capacities")
        print("  - Relaxing time windows")
        print("  - Reducing resource requirements")
        print("  - Increasing solver time limit")
    
    print("=" * 70)


def main():
    """Main execution function"""
    print("=" * 70)
    print("MULTI-PROJECT RESOURCE-CONSTRAINED SCHEDULING")
    print("Using Google OR-Tools CP-SAT Solver")
    print("=" * 70)
    
    # Load data
    projects, resources, technicians = load_data()
    
    # Create scheduler
    scheduler = IndividualTechnicianScheduler(projects, resources, technicians)
    
    # Build model
    scheduler.build_model()
    
    # Solve
    result = scheduler.solve()
    
    # Print summary
    print_summary(result)
    
    # Create visualizations
    if result.is_feasible():
        visualizer = ScheduleVisualizer(result, resources)
        save_results(result, visualizer)
        
        print("\n✓ Optimization complete!")
        print(f"  Open {config.OUTPUT_DIR}/{config.GANTT_HTML} to view project Gantt chart")
        print(f"  Open {config.OUTPUT_DIR}/{config.TECHNICIAN_GANTT_HTML} to view technician Gantt chart")
        print(f"  Open {config.OUTPUT_DIR}/{config.RESOURCE_UTILIZATION_HTML} to view resource utilization")
    else:
        print("\n✗ No feasible solution found")
    
    return result


if __name__ == "__main__":
    main()