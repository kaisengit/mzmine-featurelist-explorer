"""MZmine XML Explorer Package.

A tool for analyzing and visualizing the structure of MZmine XML files,
generating diagrams in Mermaid and Graphviz DOT formats.
"""

from .core import (
    RenderOptions,
    render_graphviz_dot,
    render_mermaid_flow,
)

__version__ = "0.1.0"
__all__ = [
    "RenderOptions",
    "render_graphviz_dot",
    "render_mermaid_flow",
]
