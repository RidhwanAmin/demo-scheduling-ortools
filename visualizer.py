"""
Visualization tools for project schedules and resource utilization
"""
import plotly.figure_factory as ff
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import List, Dict
from datetime import datetime, timedelta
import config
from models import ScheduleResult, WorkOrder, ResourceUtilization, Resource


class ScheduleVisualizer:
    """Creates visualizations for scheduling results"""
    
    def __init__(self, result: ScheduleResult, resources: Dict[str, Resource]):
        self.result = result
        self.resources = resources
        
    def create_gantt_chart(self, save_path: str = None) -> go.Figure:
        """Create Gantt chart showing all scheduled work orders"""
        if not self.result.is_feasible():
            print("Cannot create Gantt chart: No feasible solution found")
            return None
        
        print("\nCreating Gantt chart...")
        
        # Prepare data for Gantt chart
        gantt_data = []
        
        # Base date for visualization (arbitrary)
        base_date = datetime(2025, 1, 1)
        
        for project in self.result.projects:
            for wo in project.work_orders:
                if not wo.is_scheduled():
                    continue
                
                # Convert hours to dates for visualization
                start_date = base_date + timedelta(hours=wo.scheduled_start)
                finish_date = base_date + timedelta(hours=wo.scheduled_end)
                
                # Resource summary
                resources_used = [f"{k}:{v}" for k, v in wo.resource_requirements.items() if v > 0]
                resource_str = ", ".join(resources_used)
                
                gantt_data.append(dict(
                    Task=f"{wo.project_id}-WO{wo.work_order_id}",
                    Start=start_date,
                    Finish=finish_date,
                    Resource=wo.project_id,
                    Description=f"{wo.hours_required}h | {resource_str}"
                ))
        
        if not gantt_data:
            print("No scheduled work orders to visualize")
            return None
        
        # Generate enough colors for all unique projects
        unique_projects = sorted(list(set(item['Resource'] for item in gantt_data)))
        num_projects = len(unique_projects)
        
        # Generate colors using a colorscale that has enough variety
        colors = px.colors.sample_colorscale("turbo", [n/(num_projects-1) for n in range(num_projects)]) if num_projects > 1 else ['rgb(31, 119, 180)']
        
        # Create Gantt chart with explicit colors
        fig = ff.create_gantt(
            gantt_data,
            colors=colors,
            index_col='Resource',
            show_colorbar=True,
            group_tasks=True,
            showgrid_x=True,
            showgrid_y=True,
            title='Multi-Project Resource-Constrained Schedule'
        )
        
        # Update layout
        fig.update_layout(
            height=config.GANTT_CHART_HEIGHT,
            width=config.GANTT_CHART_WIDTH,
            xaxis_title="Timeline (Week Equivalents)",
            yaxis_title="Work Orders by Project",
            font=dict(size=10)
        )
        
        # Save if path provided
        if save_path:
            fig.write_html(save_path)
            print(f"Gantt chart saved to: {save_path}")
        
        return fig
    
    def create_technician_gantt_chart(self, save_path: str = None) -> go.Figure:
        """Create Gantt chart showing assignments for each individual technician"""
        if not self.result.is_feasible():
            print("Cannot create technician Gantt chart: No feasible solution found")
            return None
        
        print("\nCreating technician-focused Gantt chart...")
        
        # Prepare data for Gantt chart (one row per technician)
        gantt_data = []
        
        # Base date for visualization (arbitrary)
        base_date = datetime(2025, 1, 1)
        
        # Collect all technician assignments
        tech_assignments = {}  # tech_id -> list of assignments
        
        for project in self.result.projects:
            for wo in project.work_orders:
                if not wo.is_scheduled():
                    continue
                
                # Get technician assignments for this work order
                for assignment in wo.technician_assignments:
                    tech_id = assignment.technician_id
                    
                    if tech_id not in tech_assignments:
                        tech_assignments[tech_id] = []
                    
                    tech_assignments[tech_id].append({
                        'assignment': assignment,
                        'work_order': wo,
                        'project': project
                    })
        
        # Sort technicians for consistent display
        sorted_techs = sorted(tech_assignments.keys())
        
        # Create Gantt data
        for tech_id in sorted_techs:
            assignments = tech_assignments[tech_id]
            
            for item in assignments:
                assignment = item['assignment']
                wo = item['work_order']
                project = item['project']
                
                # Convert hours to dates for visualization
                start_date = base_date + timedelta(hours=assignment.start_hour)
                finish_date = base_date + timedelta(hours=assignment.end_hour)
                
                # Task description
                task_name = f"{project.project_id}-WO{wo.work_order_id}"
                
                gantt_data.append(dict(
                    Task=task_name,
                    Start=start_date,
                    Finish=finish_date,
                    Resource=tech_id,
                    Description=f"{wo.hours_required}h | {project.project_id} WO{wo.work_order_id}"
                ))
        
        if not gantt_data:
            print("No technician assignments to visualize")
            return None
        
        # Generate enough colors for all unique projects
        unique_projects = sorted(list(set(item['Task'].split('-')[0] for item in gantt_data)))
        num_projects = len(unique_projects)
        
        # Generate colors using a colorscale that has enough variety
        colors = px.colors.sample_colorscale("turbo", [n/(num_projects-1) for n in range(num_projects)]) if num_projects > 1 else ['rgb(31, 119, 180)']
        
        # Create Gantt chart with explicit colors
        fig = ff.create_gantt(
            gantt_data,
            colors=colors,
            index_col='Resource',
            show_colorbar=True,
            group_tasks=True,
            showgrid_x=True,
            showgrid_y=True,
            title='Technician Assignment Schedule'
        )
        
        # Update layout
        fig.update_layout(
            height=max(800, len(sorted_techs) * 40),  # Scale height with number of technicians
            width=config.GANTT_CHART_WIDTH,
            xaxis_title="Timeline (Week Equivalents)",
            yaxis_title="Technicians",
            font=dict(size=10)
        )
        
        # Save if path provided
        if save_path:
            fig.write_html(save_path)
            print(f"Technician Gantt chart saved to: {save_path}")
        
        return fig
    
    def create_resource_utilization_chart(self, save_path: str = None) -> go.Figure:
        """Create resource utilization chart over time"""
        if not self.result.is_feasible():
            print("Cannot create utilization chart: No feasible solution found")
            return None
        
        print("\nCreating resource utilization chart...")
        
        # Calculate utilization for each resource by week
        resource_utilization = {}
        for resource_name, resource in self.resources.items():
            resource_utilization[resource_name] = {week: 0 for week in range(1, config.TOTAL_WEEKS + 1)}
        
        # Sum up resource usage per week
        for project in self.result.projects:
            for wo in project.work_orders:
                if not wo.is_scheduled():
                    continue
                
                start_week = int(wo.start_week_scheduled)
                end_week = int(wo.end_week_scheduled) + 1
                
                for week in range(start_week, end_week + 1):
                    if week > config.TOTAL_WEEKS:
                        break
                    for resource_name, demand in wo.resource_requirements.items():
                        if demand > 0 and resource_name in resource_utilization:
                            resource_utilization[resource_name][week] += demand
        
        # Create subplots: one for equipment, one for technicians
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Equipment Utilization', 'Technician Utilization'),
            vertical_spacing=0.15
        )
        
        # Equipment resources (A1, A2)
        equipment_resources = ['A1', 'A2']
        for resource_name in equipment_resources:
            if resource_name not in self.resources:
                continue
            
            weeks = sorted(resource_utilization[resource_name].keys())
            utilization = [resource_utilization[resource_name][w] for w in weeks]
            capacity = self.resources[resource_name].capacity
            
            fig.add_trace(
                go.Scatter(
                    x=weeks,
                    y=utilization,
                    mode='lines+markers',
                    name=resource_name,
                    line=dict(width=2)
                ),
                row=1, col=1
            )
            
            # Add capacity line
            fig.add_trace(
                go.Scatter(
                    x=weeks,
                    y=[capacity] * len(weeks),
                    mode='lines',
                    name=f'{resource_name} Capacity',
                    line=dict(dash='dash', width=1),
                    showlegend=False
                ),
                row=1, col=1
            )
        
        # Technician resources (B1, B2, B3)
        technician_resources = ['B1', 'B2', 'B3']
        for resource_name in technician_resources:
            if resource_name not in self.resources:
                continue
            
            weeks = sorted(resource_utilization[resource_name].keys())
            utilization = [resource_utilization[resource_name][w] for w in weeks]
            capacity = self.resources[resource_name].capacity
            
            fig.add_trace(
                go.Scatter(
                    x=weeks,
                    y=utilization,
                    mode='lines+markers',
                    name=resource_name,
                    line=dict(width=2)
                ),
                row=2, col=1
            )
            
            # Add capacity line
            fig.add_trace(
                go.Scatter(
                    x=weeks,
                    y=[capacity] * len(weeks),
                    mode='lines',
                    name=f'{resource_name} Capacity',
                    line=dict(dash='dash', width=1),
                    showlegend=False
                ),
                row=2, col=1
            )
        
        # Update layout
        fig.update_xaxes(title_text="Week", row=1, col=1)
        fig.update_xaxes(title_text="Week", row=2, col=1)
        fig.update_yaxes(title_text="Units Used", row=1, col=1)
        fig.update_yaxes(title_text="Units Used", row=2, col=1)
        
        fig.update_layout(
            height=800,
            width=config.GANTT_CHART_WIDTH,
            title_text="Resource Utilization Over Time",
            showlegend=True
        )
        
        # Save if path provided
        if save_path:
            fig.write_html(save_path)
            print(f"Resource utilization chart saved to: {save_path}")
        
        return fig
    
    def create_summary_table(self) -> pd.DataFrame:
        """Create summary table of scheduled work orders"""
        if not self.result.is_feasible():
            print("Cannot create summary: No feasible solution found")
            return None
        
        data = []
        for project in self.result.projects:
            for wo in project.work_orders:
                if not wo.is_scheduled():
                    continue
                
                resources_used = ", ".join([f"{k}:{v}" for k, v in wo.resource_requirements.items() if v > 0])
                
                data.append({
                    'Project': wo.project_id,
                    'Sequence': wo.sequence,
                    'Work Order': wo.work_order_id,
                    'Duration (hours)': wo.hours_required,
                    'Time Window': f"Week {wo.start_week}-{wo.end_week}",
                    'Scheduled Start': f"Week {wo.start_week_scheduled:.2f}",
                    'Scheduled End': f"Week {wo.end_week_scheduled:.2f}",
                    'Resources': resources_used
                })
        
        df = pd.DataFrame(data)
        return df