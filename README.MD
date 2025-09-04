# MZmine FeatureList Explorer

A Python package for analyzing and visualizing the hierarchical structure of MZmine XML files. This tool generates interactive diagrams in Mermaid and Graphviz DOT formats to help understand the complex nested data structures used by MZmine for storing mass spectrometry processing results.

## Repository

**GitHub**: [https://github.com/kaisengit/mzmine-featurelist-explorer](https://github.com/kaisengit/mzmine-featurelist-explorer)

## Overview

MZmine produces XML files with complex hierarchical structures containing:

- Feature lists with measurement data
- Compound annotations and database identifications  
- Chromatographic and spectral information
- Quality scores and confidence metrics
- Batch processing configurations

This package parses these XML files and creates visual diagrams that make the structure easy to understand and navigate.

## Features

- **Automatic Structure Discovery**: Parses XML files and identifies all element types, attributes, and hierarchical relationships
- **Multiple Output Formats**: Generates both Mermaid flowcharts and Graphviz DOT diagrams
- **Configurable Rendering**: Adjust depth limits, sample sizes, and grouping options
- **Command-Line Interface**: Easy-to-use CLI for batch processing
- **Jupyter Notebook Interface**: Interactive exploration and customization
- **Leaf Node Grouping**: Intelligently groups similar leaf elements for cleaner diagrams

## Installation

### Development Installation (Recommended)

Install the package in development mode for easy editing and testing:

#### Using pip (editable install)

```bash
# Clone or navigate to the mzmine_explore_featurelist directory
cd mzmine_explore_featurelist

# Modern approach (recommended - uses pyproject.toml)
pip install -e .

# Or install with development dependencies
pip install -e ".[dev]"

# Legacy approach (if modern approach fails)
pip install -e . --config-settings editable_mode=compat
```

#### Using conda (development environment)

```bash
# Create a new conda environment
conda create -n mzmine-featurelist-explorer python=3.9

# Activate the environment
conda activate mzmine-featurelist-explorer

# Navigate to the project directory
cd mzmine_explore_featurelist

# Set up development installation (proper conda way)
conda develop src/

# Alternative: Use pip if conda develop is not available
# pip install -e .

# Note: conda develop may need to be installed first:
# conda install conda-build

# Optional: Install Jupyter for notebook usage
conda install jupyter notebook
```

### Local Development Setup (without installation)

```bash
# Clone or navigate to the mzmine_explore_featurelist directory
cd mzmine_explore_featurelist

# The package is ready to use with Python 3.7+
# No additional installation required for local development
```

### Production Installation

```bash
# Install from local directory
pip install /path/to/mzmine_explore_featurelist

# Or install from git repository
pip install git+https://github.com/kaisengit/mzmine-featurelist-explorer.git

# Or install from GitHub releases (when available)
pip install https://github.com/kaisengit/mzmine-featurelist-explorer/archive/main.zip
```

**Note**: This package uses modern Python packaging with `pyproject.toml` and requires setuptools >= 64 for optimal functionality.

### Verifying Installation

After installation, you can verify the package works correctly:

```bash
# Test the command-line interface
mzmine-featurelist-explorer --help

# Or use the Python module directly
python -c "from mzmine_featurelist_explorer import RenderOptions; print('✓ Package installed correctly')"
```

The package uses only Python standard library modules:

- `xml.etree.ElementTree` for XML parsing
- `dataclasses` for configuration
- `pathlib` and `os` for file handling

## Quick Start

### Command Line Interface

Generate diagrams from an MZmine XML file:

```bash
# If installed with pip
mzmine-featurelist-explorer input/feature_list_example.xml

# Or run directly from source
python generate_diagrams.py input/feature_list_example.xml

# Generate only Mermaid diagram with custom settings
mzmine-featurelist-explorer input/feature_list_example.xml --format mermaid --max-depth 10

# Specify custom output directory
mzmine-featurelist-explorer input/feature_list_example.xml --output custom_output/
```

### Python API

```python
from mzmine_featurelist_explorer import RenderOptions, render_mermaid_flow, render_graphviz_dot

# Configure rendering options
opts = RenderOptions(
    sample_rows=200,
    max_values_per_attr=20,
    tree_max_depth=15,
    values_preview_limit=3,
    group_leaves=True,
)

# Generate diagrams
mermaid_diagram = render_mermaid_flow("input/feature_list.xml", opts)
dot_diagram = render_graphviz_dot("input/feature_list.xml", opts)

# Save to files
with open("output/diagram.mermaid", "w") as f:
    f.write(mermaid_diagram)

with open("output/diagram.dot", "w") as f:
    f.write(dot_diagram)
```

### Jupyter Notebook

Use the provided `mzmine_explore_featurelist.ipynb` notebook for interactive exploration:

1. **Install the package** (recommended): `pip install -e .`
2. **Start Jupyter**: `jupyter notebook` or `jupyter lab`
3. **Open the notebook**: `mzmine_explore_featurelist.ipynb`
4. **Update the XML path**: Modify the `xml_path` variable to point to your XML file
5. **Run the cells**: Execute all cells to generate and export diagrams
6. **Experiment**: Try different `RenderOptions` settings to customize output

The notebook will automatically detect if the package is installed or use the local development version.

## Usage Modes

The MZmine Explorer package can be used in three different ways:

### 1. Installed Package (Recommended)

After installing with `pip install -e .`, you get:

- **Console command**: `mzmine-featurelist-explorer input/file.xml`
- **Python imports**: `from mzmine_featurelist_explorer import RenderOptions`
- **Jupyter notebook**: Full package integration

### 2. Local Development (No Installation)

Using the package directly from source:

- **Direct script**: `python generate_diagrams.py input/file.xml`
- **Python imports**: Add `src/` to path and import
- **Jupyter notebook**: Automatic fallback to local development mode

### 3. Conda Environment

Best for isolated development environments:

```bash
conda create -n mzmine-featurelist-explorer python=3.9
conda activate mzmine-featurelist-explorer
cd mzmine_explore_featurelist
conda develop src/                    # Proper conda development setup
mzmine-featurelist-explorer input/file.xml        # Use the package
```

The `RenderOptions` class provides fine-grained control over diagram generation:

| Option | Default | Description |
|--------|---------|-------------|
| `sample_rows` | 200 | Maximum number of XML elements to process |
| `max_values_per_attr` | 20 | Maximum unique values to collect per attribute |
| `tree_max_depth` | 15 | Maximum tree depth to render |
| `values_preview_limit` | 3 | Number of sample values to show in diagrams |
| `group_leaves` | True | Group similar leaf nodes together |
| `indent` | "  " | Indentation string for text output |

## Output Formats

### Mermaid Flowcharts

- **File extension**: `.mermaid`
- **Viewable in**: GitHub, GitLab, Mermaid Live Editor, VS Code with Mermaid extension
- **Features**: Interactive, version-control friendly, embeddable in documentation

### Graphviz DOT

- **File extension**: `.dot`
- **Viewable with**: Graphviz tools, yEd, draw.io, VS Code with Graphviz extension
- **Features**: Professional layout algorithms, high-quality SVG/PNG output
- **Convert to SVG**: `dot -Tsvg diagram.dot -o diagram.svg`

## Example Use Cases

### NTSuisse Platform Integration

- Understand MZmine output structure for database design
- Plan data extraction and import workflows
- Validate processing pipeline outputs
- Design API endpoints for feature data access

### MZmine Workflow Development  

- Explore available data types and annotations
- Understand compound identification hierarchies
- Plan custom export formats
- Debug processing configurations

### Research and Analysis

- Document data structures in publications
- Train team members on MZmine output format
- Compare structure changes between MZmine versions
- Validate data completeness and quality

## File Structure

```
mzmine_explore_featurelist/
├── README.MD                          # This file
├── generate_diagrams.py               # CLI interface
├── mzmine_explore_featurelist.ipynb        # Jupyter notebook interface
├── src/
│   └── mzmine_featurelist_explorer/
│       ├── __init__.py               # Package initialization
│       └── core.py                   # Core parsing and rendering logic
├── input/                            # Place your XML files here
│   └── feature_list_example.xml
└── output/                           # Generated diagrams appear here
    ├── feature_list_example.mermaid
    ├── feature_list_example.dot
    └── feature_list_example.svg
```

## CLI Reference

```
usage: generate_diagrams.py [-h] [-o OUTPUT] [-f {both,mermaid,dot}]
                           [--sample-rows SAMPLE_ROWS] [--max-values MAX_VALUES]
                           [--max-depth MAX_DEPTH] [--values-preview VALUES_PREVIEW]
                           [--no-group-leaves]
                           xml_file

positional arguments:
  xml_file              Path to MZmine XML file to analyze

optional arguments:
  -h, --help            show this help message and exit
  -o OUTPUT, --output OUTPUT
                        Output directory (default: ./output)
  -f {both,mermaid,dot}, --format {both,mermaid,dot}
                        Output format (default: both)
  --sample-rows SAMPLE_ROWS
                        Maximum number of sample rows to process (default: 200)
  --max-values MAX_VALUES
                        Maximum values per attribute to display (default: 20)
  --max-depth MAX_DEPTH
                        Maximum tree depth to render (default: 15)
  --values-preview VALUES_PREVIEW
                        Number of sample values to show in preview (default: 3)
  --no-group-leaves     Don't group leaf nodes together
```

## Contributing

This package was developed as part of the NTSuisse mass spectrometry platform.

### Development Setup

1. Ensure Python 3.7+ is installed
2. Navigate to the `mzmine_explore_featurelist` directory  
3. Install in development mode: `pip install -e .` or `conda develop src/`
4. Make changes to the source code in `src/mzmine_featurelist_explorer/`
5. Test with the CLI or Jupyter notebook
6. Update documentation as needed

### Code Structure

- **`core.py`**: Main parsing and rendering logic
- **`generate_diagrams.py`**: Command-line interface
- **`mzmine_explore_featurelist.ipynb`**: Interactive Jupyter interface
- **`__init__.py`**: Package API exports

## License

MIT License - Part of the NTSuisse platform project.

See the [GitHub repository](https://github.com/kaisengit/mzmine-featurelist-explorer) for more details and contributions.
