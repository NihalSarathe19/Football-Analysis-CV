import plotly.graph_objects as go
import plotly.io as pio

# Define the data for the comprehensive system table

# System Components section
system_components = [
    ("Ball Detection", "Algorithm", "YOLOv8"),
    ("Ball Detection", "Precision", "92%"),
    ("Ball Detection", "FPS", "30 FPS"),
    ("Pose Estimation", "Algorithm", "MediaPipe BlazePose"),
    ("Pose Estimation", "Landmarks", "33 Landmarks"),
    ("Pose Estimation", "Accuracy", "95%"),
    ("Optical Flow", "Algorithm", "Lucas-Kanade"),
    ("Optical Flow", "Function", "Ball Rotation"),
    ("Optical Flow", "Accuracy", "80-85%"),
    ("Touch Detection", "Algorithm", "Distance-based"),
    ("Touch Detection", "Accuracy", "89%"),
    ("Velocity Calc", "Type", "Real-time Track"),
    ("Velocity Calc", "Precision", "Sub-pixel"),
]

# Technical Specifications section
tech_specs = [
    ("Programming", "Language", "Python 3.8+"),
    ("Computer Vision", "Library", "OpenCV 4.8+"),
    ("Deep Learning", "Framework", "YOLOv8, MediaPipe"),
    ("Processing", "Speed", "28-32ms/frame"),
    ("Memory Usage", "During Process", "<2GB"),
    ("Real-time", "Capability", "30 FPS"),
]

# Deliverables section
deliverables = [
    ("Annotated Video", "Feature", "Dynamic overlay"),
    ("CSV Data", "Content", "Frame analysis"),
    ("Tech Report", "Type", "Methodology"),
    ("Analysis Charts", "Includes", "Touch/velocity"),
]

# Performance Metrics section
performance_metrics = [
    ("Touch Detection", "L/R Accuracy", "95%"),
    ("Ball Rotation", "Classification", "3-way direction"),
    ("Player Velocity", "Range", "0-10 m/s"),
    ("Processing", "Latency", "<33ms"),
    ("System", "Robustness", "Varied lighting"),
]

# Build table data with all sections
table_data = {
    "Section": [],
    "Component": [],
    "Specification": [],
    "Value": []
}

# Section information
sections = [
    ("SYSTEM COMPONENTS", system_components),
    ("TECHNICAL SPECS", tech_specs), 
    ("DELIVERABLES", deliverables),
    ("PERFORMANCE METRICS", performance_metrics)
]

# Build the complete table
for section_name, section_data in sections:
    # Add section header row
    table_data["Section"].append(f"<b>{section_name}</b>")
    table_data["Component"].append("")
    table_data["Specification"].append("")
    table_data["Value"].append("")
    
    # Add section data rows
    for comp, spec, val in section_data:
        table_data["Section"].append("")
        table_data["Component"].append(comp)
        table_data["Specification"].append(spec)
        table_data["Value"].append(val)

# Create color scheme for rows
section_colors = ["#B3E5EC", "#FFCDD2", "#A5D6A7", "#9FA8B0"]
row_colors = []
color_index = 0

for i, section_text in enumerate(table_data["Section"]):
    if section_text.startswith("<b>"):  # Section header
        row_colors.append(section_colors[color_index])
        color_index += 1
    else:  # Data row - alternate between section color and white
        if (i % 2) == 0:
            row_colors.append('white')
        else:
            row_colors.append('#F8F9FA')  # Very light gray for alternation

# Create the table with improved styling
fig = go.Figure(data=[go.Table(
    columnwidth=[140, 120, 130, 130],
    header=dict(
        values=['<b>Section</b>', '<b>Component</b>', '<b>Specification</b>', '<b>Value</b>'],
        fill_color='#13343B',
        font=dict(color='white', size=14, family="Arial"),
        align='center',
        height=35,
        line=dict(color='white', width=2)
    ),
    cells=dict(
        values=[table_data["Section"], 
                table_data["Component"], 
                table_data["Specification"], 
                table_data["Value"]],
        fill_color=[row_colors, row_colors, row_colors, row_colors],
        align=['center', 'left', 'left', 'left'],
        font=dict(size=11, family="Arial"),
        height=28,
        line=dict(color='#CCCCCC', width=1)
    )
)])

fig.update_layout(
    title="CV Football Analysis System Dashboard",
    font=dict(family="Arial"),
    paper_bgcolor='white'
)

# Save as both PNG and SVG
fig.write_image("cv_football_dashboard.png")
fig.write_image("cv_football_dashboard.svg", format="svg")