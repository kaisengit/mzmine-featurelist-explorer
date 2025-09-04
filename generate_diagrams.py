#!/usr/bin/env python3
"""Command-line interface for MZmine XML Explorer.

Generate Mermaid and Graphviz DOT diagrams from MZmine XML files.
"""

import argparse
import os
import sys
from pathlib import Path

# Add src to path for local development
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mzmine_featurelist_explorer import (
    RenderOptions,
    render_graphviz_dot,
    render_mermaid_flow,
)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Generate diagrams from MZmine XML files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s input/feature_list.xml
  %(prog)s input/feature_list.xml --output custom_output/
  %(prog)s input/feature_list.xml --format mermaid --max-depth 10
        """,
    )

    # Input/Output arguments
    parser.add_argument("xml_file", help="Path to MZmine XML file to analyze")
    parser.add_argument(
        "-o",
        "--output",
        default="./output",
        help="Output directory (default: ./output)",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=["both", "mermaid", "dot"],
        default="both",
        help="Output format (default: both)",
    )

    # Rendering options
    parser.add_argument(
        "--sample-rows",
        type=int,
        default=200,
        help="Maximum number of sample rows to process (default: 200)",
    )
    parser.add_argument(
        "--max-values",
        type=int,
        default=20,
        help="Maximum values per attribute to display (default: 20)",
    )
    parser.add_argument(
        "--max-depth",
        type=int,
        default=15,
        help="Maximum tree depth to render (default: 15)",
    )
    parser.add_argument(
        "--values-preview",
        type=int,
        default=3,
        help="Number of sample values to show in preview (default: 3)",
    )
    parser.add_argument(
        "--no-group-leaves", action="store_true", help="Don't group leaf nodes together"
    )

    args = parser.parse_args()

    # Validate input file
    if not os.path.isfile(args.xml_file):
        print(f"Error: Input file '{args.xml_file}' not found", file=sys.stderr)
        sys.exit(1)

    # Create output directory
    os.makedirs(args.output, exist_ok=True)

    # Set up render options
    opts = RenderOptions(
        sample_rows=args.sample_rows,
        max_values_per_attr=args.max_values,
        tree_max_depth=args.max_depth,
        indent="  ",
        values_preview_limit=args.values_preview,
        group_leaves=not args.no_group_leaves,
    )

    # Get base filename for output
    base_name = os.path.splitext(os.path.basename(args.xml_file))[0]

    try:
        # Generate Mermaid diagram
        if args.format in ["both", "mermaid"]:
            print("Generating Mermaid diagram...")
            mermaid_text = render_mermaid_flow(args.xml_file, opts)
            mermaid_path = os.path.join(args.output, f"{base_name}.mermaid")

            with open(mermaid_path, "w", encoding="utf-8") as f:
                f.write(mermaid_text)

            print(f"✓ Saved Mermaid diagram to: {mermaid_path}")
            print(f"  Lines: {len(mermaid_text.splitlines())}")

        # Generate Graphviz DOT diagram
        if args.format in ["both", "dot"]:
            print("Generating Graphviz DOT diagram...")
            dot_text = render_graphviz_dot(args.xml_file, opts)
            dot_path = os.path.join(args.output, f"{base_name}.dot")

            with open(dot_path, "w", encoding="utf-8") as f:
                f.write(dot_text)

            print(f"✓ Saved Graphviz DOT diagram to: {dot_path}")
            print(f"  You can render SVG with: dot -Tsvg {dot_path} -o {base_name}.svg")

        print(f"\n✓ Analysis complete! Output saved to: {args.output}")

    except Exception as e:
        print(f"Error processing XML file: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
