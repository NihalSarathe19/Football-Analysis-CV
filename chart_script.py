# Create a comprehensive flowchart for Computer Vision Football Analysis System
diagram_code = """
flowchart TD
    A((Start)) --> B{Input Source?}
    B -->|YouTube URL| C[Video Download]
    B -->|Local File| D[Video Processing]
    C --> D
    D --> E[Frame Extraction]
    E --> F[Ball Detection<br/>YOLOv8]
    E --> G[Pose Estimation<br/>MediaPipe]
    E --> H[Previous Frame<br/>Storage]
    F --> I[Touch Detection<br/>Analysis]
    G --> I
    F --> J[Ball Rotation<br/>Detection]
    H --> J
    F --> K[Velocity<br/>Calculation]
    H --> K
    I --> L[Dynamic<br/>Annotation]
    J --> L
    K --> L
    L --> M[Generate Outputs]
    M --> N[Annotated Video<br/>CSV Data<br/>Statistical Report]
    N --> O{More Frames?}
    O -->|Yes| E
    O -->|No| P((End))
    
    style A fill:#1FB8CD
    style P fill:#1FB8CD
    style B fill:#DB4545
    style O fill:#DB4545
    style C fill:#2E8B57
    style D fill:#2E8B57
    style E fill:#2E8B57
    style F fill:#5D878F
    style G fill:#5D878F
    style H fill:#5D878F
    style I fill:#D2BA4C
    style J fill:#D2BA4C
    style K fill:#D2BA4C
    style L fill:#B4413C
    style M fill:#964325
    style N fill:#944454
"""

# Create the mermaid diagram
png_path, svg_path = create_mermaid_diagram(diagram_code, 'cv_football_analysis_flowchart.png', 'cv_football_analysis_flowchart.svg')
print(f"Flowchart saved as PNG: {png_path}")
print(f"Flowchart saved as SVG: {svg_path}")