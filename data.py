"""
Project scheduling data - Work orders with resource requirements and time windows
"""

# Each row represents a work order with:
# - project: Project ID
# - sequence: Order within project (must be sequential)
# - work_order: Unique work order ID
# - hours_required: Duration in hours
# - start_week: Earliest start week
# - end_week: Latest end week
# - A1, A2: Equipment resource requirements
# - B1, B2, B3: Technician resource requirements

PROJECT_DATA = [
    {'project': 'P1', 'sequence': 1, 'work_order': 1, 'hours_required': 12, 'start_week': 1, 'end_week': 2, 'A1': 0, 'A2': 0, 'B1': 0, 'B2': 2, 'B3': 0},
    {'project': 'P2', 'sequence': 1, 'work_order': 2, 'hours_required': 8, 'start_week': 1, 'end_week': 2, 'A1': 1, 'A2': 0, 'B1': 1, 'B2': 2, 'B3': 0},
    {'project': 'P3', 'sequence': 1, 'work_order': 3, 'hours_required': 28, 'start_week': 2, 'end_week': 4, 'A1': 2, 'A2': 0, 'B1': 0, 'B2': 0, 'B3': 3},
    {'project': 'P3', 'sequence': 2, 'work_order': 4, 'hours_required': 16, 'start_week': 2, 'end_week': 4, 'A1': 0, 'A2': 0, 'B1': 1, 'B2': 2, 'B3': 0},
    {'project': 'P4', 'sequence': 1, 'work_order': 5, 'hours_required': 12, 'start_week': 1, 'end_week': 3, 'A1': 0, 'A2': 0, 'B1': 0, 'B2': 2, 'B3': 0},
    {'project': 'P5', 'sequence': 1, 'work_order': 6, 'hours_required': 52, 'start_week': 1, 'end_week': 2, 'A1': 0, 'A2': 1, 'B1': 0, 'B2': 2, 'B3': 3},
    {'project': 'P6', 'sequence': 1, 'work_order': 7, 'hours_required': 12, 'start_week': 1, 'end_week': 3, 'A1': 1, 'A2': 0, 'B1': 0, 'B2': 0, 'B3': 2},
    {'project': 'P7', 'sequence': 1, 'work_order': 8, 'hours_required': 8, 'start_week': 1, 'end_week': 3, 'A1': 0, 'A2': 0, 'B1': 0, 'B2': 3, 'B3': 0},
    {'project': 'P7', 'sequence': 2, 'work_order': 9, 'hours_required': 8, 'start_week': 1, 'end_week': 3, 'A1': 0, 'A2': 0, 'B1': 0, 'B2': 3, 'B3': 0},
    {'project': 'P7', 'sequence': 3, 'work_order': 10, 'hours_required': 8, 'start_week': 1, 'end_week': 3, 'A1': 0, 'A2': 0, 'B1': 0, 'B2': 3, 'B3': 0},
    {'project': 'P8', 'sequence': 1, 'work_order': 11, 'hours_required': 16, 'start_week': 2, 'end_week': 4, 'A1': 0, 'A2': 0, 'B1': 2, 'B2': 1, 'B3': 0},
    {'project': 'P9', 'sequence': 1, 'work_order': 12, 'hours_required': 20, 'start_week': 1, 'end_week': 3, 'A1': 0, 'A2': 0, 'B1': 1, 'B2': 1, 'B3': 0},
    {'project': 'P9', 'sequence': 2, 'work_order': 13, 'hours_required': 16, 'start_week': 1, 'end_week': 3, 'A1': 0, 'A2': 0, 'B1': 1, 'B2': 1, 'B3': 0},
    {'project': 'P10', 'sequence': 1, 'work_order': 14, 'hours_required': 12, 'start_week': 1, 'end_week': 2, 'A1': 1, 'A2': 0, 'B1': 2, 'B2': 0, 'B3': 0},
    {'project': 'P11', 'sequence': 1, 'work_order': 15, 'hours_required': 16, 'start_week': 2, 'end_week': 4, 'A1': 0, 'A2': 0, 'B1': 1, 'B2': 0, 'B3': 1},
    {'project': 'P12', 'sequence': 1, 'work_order': 16, 'hours_required': 16, 'start_week': 2, 'end_week': 4, 'A1': 0, 'A2': 0, 'B1': 2, 'B2': 0, 'B3': 0},
    {'project': 'P12', 'sequence': 2, 'work_order': 17, 'hours_required': 28, 'start_week': 2, 'end_week': 4, 'A1': 0, 'A2': 1, 'B1': 2, 'B2': 0, 'B3': 0},
    {'project': 'P13', 'sequence': 1, 'work_order': 18, 'hours_required': 12, 'start_week': 1, 'end_week': 2, 'A1': 0, 'A2': 0, 'B1': 0, 'B2': 0, 'B3': 1},
    {'project': 'P14', 'sequence': 1, 'work_order': 19, 'hours_required': 20, 'start_week': 3, 'end_week': 5, 'A1': 0, 'A2': 0, 'B1': 0, 'B2': 0, 'B3': 2},
    {'project': 'P14', 'sequence': 2, 'work_order': 20, 'hours_required': 12, 'start_week': 3, 'end_week': 5, 'A1': 1, 'A2': 0, 'B1': 3, 'B2': 0, 'B3': 0},
    {'project': 'P14', 'sequence': 3, 'work_order': 21, 'hours_required': 24, 'start_week': 3, 'end_week': 5, 'A1': 1, 'A2': 0, 'B1': 0, 'B2': 0, 'B3': 2},
    {'project': 'P15', 'sequence': 1, 'work_order': 22, 'hours_required': 12, 'start_week': 1, 'end_week': 3, 'A1': 0, 'A2': 0, 'B1': 1, 'B2': 0, 'B3': 0},
    {'project': 'P16', 'sequence': 1, 'work_order': 23, 'hours_required': 12, 'start_week': 2, 'end_week': 4, 'A1': 1, 'A2': 0, 'B1': 0, 'B2': 0, 'B3': 2},
    {'project': 'P16', 'sequence': 2, 'work_order': 24, 'hours_required': 12, 'start_week': 2, 'end_week': 4, 'A1': 1, 'A2': 0, 'B1': 0, 'B2': 0, 'B3': 2},
    {'project': 'P17', 'sequence': 1, 'work_order': 25, 'hours_required': 12, 'start_week': 3, 'end_week': 5, 'A1': 0, 'A2': 1, 'B1': 1, 'B2': 0, 'B3': 0},
    {'project': 'P18', 'sequence': 1, 'work_order': 26, 'hours_required': 16, 'start_week': 3, 'end_week': 4, 'A1': 0, 'A2': 0, 'B1': 0, 'B2': 1, 'B3': 0},
    {'project': 'P19', 'sequence': 1, 'work_order': 27, 'hours_required': 64, 'start_week': 4, 'end_week': 5, 'A1': 0, 'A2': 1, 'B1': 3, 'B2': 0, 'B3': 0},
    {'project': 'P20', 'sequence': 1, 'work_order': 28, 'hours_required': 4, 'start_week': 4, 'end_week': 5, 'A1': 1, 'A2': 0, 'B1': 1, 'B2': 0, 'B3': 0},
    {'project': 'P20', 'sequence': 2, 'work_order': 29, 'hours_required': 8, 'start_week': 4, 'end_week': 5, 'A1': 1, 'A2': 0, 'B1': 1, 'B2': 0, 'B3': 0},
    {'project': 'P20', 'sequence': 3, 'work_order': 30, 'hours_required': 8, 'start_week': 4, 'end_week': 5, 'A1': 1, 'A2': 0, 'B1': 1, 'B2': 0, 'B3': 0},
    {'project': 'P21', 'sequence': 1, 'work_order': 31, 'hours_required': 12, 'start_week': 3, 'end_week': 5, 'A1': 1, 'A2': 0, 'B1': 1, 'B2': 2, 'B3': 0},
    {'project': 'P22', 'sequence': 1, 'work_order': 32, 'hours_required': 24, 'start_week': 3, 'end_week': 5, 'A1': 0, 'A2': 0, 'B1': 2, 'B2': 0, 'B3': 0},
    {'project': 'P22', 'sequence': 2, 'work_order': 33, 'hours_required': 12, 'start_week': 3, 'end_week': 5, 'A1': 1, 'A2': 0, 'B1': 2, 'B2': 0, 'B3': 0},
    {'project': 'P23', 'sequence': 1, 'work_order': 34, 'hours_required': 16, 'start_week': 2, 'end_week': 5, 'A1': 0, 'A2': 0, 'B1': 1, 'B2': 0, 'B3': 0},
    {'project': 'P24', 'sequence': 1, 'work_order': 35, 'hours_required': 8, 'start_week': 2, 'end_week': 5, 'A1': 0, 'A2': 0, 'B1': 0, 'B2': 0, 'B3': 2},
    {'project': 'P24', 'sequence': 2, 'work_order': 36, 'hours_required': 24, 'start_week': 2, 'end_week': 5, 'A1': 0, 'A2': 1, 'B1': 0, 'B2': 0, 'B3': 2},
    {'project': 'P25', 'sequence': 1, 'work_order': 37, 'hours_required': 20, 'start_week': 4, 'end_week': 5, 'A1': 0, 'A2': 0, 'B1': 1, 'B2': 0, 'B3': 0},
]

def get_project_data():
    """Returns the project data as a list of dictionaries"""
    return PROJECT_DATA

def get_projects_list():
    """Returns a unique list of all projects"""
    return sorted(list(set(item['project'] for item in PROJECT_DATA)))

def get_work_orders_by_project(project_id):
    """Returns all work orders for a specific project, sorted by sequence"""
    return sorted(
        [wo for wo in PROJECT_DATA if wo['project'] == project_id],
        key=lambda x: x['sequence']
    )