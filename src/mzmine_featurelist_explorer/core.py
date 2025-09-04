# Imports
from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Callable, Dict, Iterable, List, Optional, Set, Tuple, Union


# XML tag helpers


def strip_ns(tag: str) -> str:
    """Remove XML namespace from a tag like {ns}Tag -> Tag.

    Parameters:
        tag: Raw element tag which might include a namespace in braces.
    Returns:
        The tag without the namespace prefix.
    """
    if tag.startswith("{"):
        close = tag.find("}")
        if close != -1:
            return tag[close + 1 :]
    return tag


def get_ns(tag: str) -> Optional[str]:
    """Extract the namespace URI from a tag if present.

    Parameters:
        tag: Raw element tag which might include a namespace in braces.
    Returns:
        The namespace URI if present, otherwise None.
    """
    if tag.startswith("{"):
        close = tag.find("}")
        if close != -1:
            return tag[1:close]
    return None

# Aggregated subschema helpers (shared by renderers)


@dataclass
class AggNode:
    """Simple tree node used for legacy aggregated schema demos.

    Attributes:
        name: Display label for this node.
        children: Mapping of child name -> AggNode.
    """

    name: str
    children: Dict[str, "AggNode"] = field(default_factory=dict)

    def ensure_child(self, name: str) -> "AggNode":
        """Get or create a child node by name."""
        if name not in self.children:
            self.children[name] = AggNode(name)
        return self.children[name]


def _label_for(elem: ET.Element) -> str:
    """Return a structural label for an element used in legacy aggregation.

    Special-cases datatype[type=...] to keep structural discriminators in the label.
    """
    tag = strip_ns(elem.tag)
    if tag == "datatype":
        t = elem.attrib.get("type")
        if t:
            return f"datatype[type={t}]"
    return tag


def _build_aggregated_schema(matches: Iterable[ET.Element], max_depth: int) -> AggNode:
    """Build a merged tree from multiple matching elements up to a max depth."""
    matches = list(matches)
    if not matches:
        return AggNode("<empty>")
    root_el = matches[0]
    root_label = _label_for(root_el)
    root = AggNode(root_label)

    def walk(e: ET.Element, n: AggNode, depth: int):
        if depth >= max_depth:
            return
        for ch in list(e):
            lbl = _label_for(ch)
            c = n.ensure_child(lbl)
            walk(ch, c, depth + 1)

    for m in matches:
        walk(m, root, 0)
    return root


def _iter_nodes(root: ET.Element, pred: Callable[[ET.Element], bool]):
    """Yield elements in the tree for which pred(element) returns True."""
    stack = [root]
    while stack:
        e = stack.pop()
        if pred(e):
            yield e
        stack.extend(list(e))


def build_aggregated_lines_for_datatype_type(
    root: ET.Element, type_name: str, max_depth: int = 5, indent: str = "  "
) -> List[str]:
    """Produce a textual aggregated view for all datatype[type=...] occurrences."""
    matches = list(
        _iter_nodes(
            root,
            lambda e: strip_ns(e.tag) == "datatype"
            and e.attrib.get("type") == type_name,
        )
    )
    if not matches:
        return [f"datatype[type={type_name}] not found"]
    schema = _build_aggregated_schema(matches, max_depth=max_depth)
    lines: List[str] = [
        f"Aggregated subschema for datatype[type={type_name}] across {len(matches)} occurrences:",
        schema.name,
    ]

    def collect(n: AggNode, depth: int):
        if depth >= max_depth:
            return
        for name, child in sorted(n.children.items()):
            lines.append(f"{indent * depth}- {name}")
            collect(child, depth + 1)

    collect(schema, 1)
    return lines


def build_aggregated_lines_for_feature_annotation(
    root: ET.Element,
    annotation_type: Optional[str] = None,
    max_depth: int = 5,
    indent: str = "  ",
) -> List[str]:
    """Produce a textual aggregated view for feature_annotation nodes.

    If annotation_type is provided, filter to that type; otherwise include all.
    """

    def pred(e: ET.Element) -> bool:
        if strip_ns(e.tag) != "feature_annotation":
            return False
        if annotation_type is None:
            return True
        return e.attrib.get("annotation_type") == annotation_type

    matches = list(_iter_nodes(root, pred))
    label = (
        "feature_annotation"
        if annotation_type is None
        else f"feature_annotation[annotation_type={annotation_type}]"
    )
    if not matches:
        return [f"{label} not found"]

    # Build schema starting one level below to include the variety of datatypes
    schema = AggNode(label)
    for m in matches:
        for ch in list(m):
            sub = _build_aggregated_schema([ch], max_depth=max_depth - 1)
            # Merge sub into schema under its label (structure-only)
            tgt = schema.ensure_child(sub.name)

            def merge(src: AggNode, dst: AggNode, depth: int):
                if depth >= max_depth:
                    return
                for k, v in src.children.items():
                    child_dst = dst.ensure_child(k)
                    merge(v, child_dst, depth + 1)

            merge(sub, tgt, 1)

    # Convert to lines
    lines: List[str] = [
        f"Aggregated subschema for {label} across {len(matches)} occurrences:",
        schema.name,
    ]

    def collect(n: AggNode, depth: int):
        if depth >= max_depth:
            return
        for name, child in sorted(n.children.items()):
            lines.append(f"{indent * depth}- {name}")
            collect(child, depth + 1)

    collect(schema, 1)
    return lines


# Core schema building and discovery


@dataclass
class RenderOptions:
    """Options controlling schema discovery and rendering.

    Attributes:
        sample_rows: Max number of <row> elements from which to sample attribute values.
        max_values_per_attr: Cap of unique values collected per attribute.
        tree_max_depth: Maximum traversal depth when building the structural tree.
        agg_max_depth: Legacy aggregate helpers' traversal depth.
        indent: Indentation used in some textual outputs (legacy).
        values_preview_limit: How many values to display per attribute (None = all).
        static_value_attrs: Per-tag attributes shown fully (ignores preview limit).
        group_leaves: If True, group >1 leaf children into a single display box.
        structural_value_exclude: Attributes per tag that should be treated structurally and not as values.
    """

    sample_rows: int = 200
    max_values_per_attr: int = 20
    tree_max_depth: int = 15
    agg_max_depth: int = 5
    indent: str = "  "
    values_preview_limit: Optional[int] = 3
    static_value_attrs: Optional[Dict[str, Set[str]]] = None
    group_leaves: bool = True  # group leaf children at the same level
    structural_value_exclude: Optional[Dict[str, Set[str]]] = (
        None  # per-tag attributes that are structural, not values
    )

    def __post_init__(self):
        # Defaults: keep "entry.name" as always-full values; treat key discriminators structurally
        if self.static_value_attrs is None:
            self.static_value_attrs = {
                "entry": {"name"},
            }
        if self.structural_value_exclude is None:
            self.structural_value_exclude = {
                "datatype": {"type"},
                "feature_annotation": {"annotation_type"},
            }


# Structural schema builder (order-preserving, with special labels for key nodes)
from dataclasses import dataclass, field


@dataclass
class Node:
    """Order-preserving schema node.

    Attributes:
        name: Display name (may include structural discriminator in brackets).
        attrs: All attribute names encountered for this node.
        attr_values: Sampled values per attribute (subject to sampling limits).
        children: Mapping of child name -> Node (child order preserved by traversal).
    """

    name: str
    attrs: Set[str] = field(default_factory=set)
    attr_values: Dict[str, Set[str]] = field(default_factory=dict)
    children: Dict[str, "Node"] = field(default_factory=dict)

    def ensure_child(self, name: str) -> "Node":
        """Get or create a child by its display name."""
        if name not in self.children:
            self.children[name] = Node(name=name)
        return self.children[name]


def build_schema(root_elem: ET.Element, opts: RenderOptions) -> Node:
    """Build a structural schema tree from an XML root element.

    Preserves child order. Values are sampled up to opts.sample_rows rows.
    Structural discriminators (e.g., datatype.type) become part of node names.
    """
    root = Node(name=strip_ns(root_elem.tag))
    row_seen = 0

    def child_label(elem: ET.Element) -> str:
        # Attach structural discriminators to node name when present
        tag = strip_ns(elem.tag)
        if tag == "datatype":
            t = elem.attrib.get("type")
            if t:
                return f"datatype[type={t}]"
        if tag == "feature_annotation":
            a = elem.attrib.get("annotation_type")
            if a:
                return f"feature_annotation[annotation_type={a}]"
        return tag

    def walk(elem: ET.Element, node: Node, allow_values: bool) -> None:
        nonlocal row_seen
        tag = strip_ns(elem.tag)
        # Track attributes and optionally sample values, excluding structural ones
        exclude = opts.structural_value_exclude.get(tag, set())
        for k, v in elem.attrib.items():
            node.attrs.add(k)
            if allow_values and k not in exclude:
                vals = node.attr_values.setdefault(k, set())
                if len(vals) < opts.max_values_per_attr:
                    vals.add(str(v))

        # Toggle values sampling after reaching sample_rows <row> elements
        if tag == "row":
            row_seen += 1
            allow_values = allow_values and (row_seen <= opts.sample_rows)

        # Traverse children preserving original order
        for ch in list(elem):
            name = child_label(ch)
            cnode = node.ensure_child(name)
            walk(ch, cnode, allow_values)

    # Start traversal with values allowed (sampling enforced inside)
    walk(root_elem, root, allow_values=True)
    return root

# Shared traversal and backend helpers to DRY Mermaid/Graphviz renderers


def compute_values_display(
    node_name: str, attr_values: Dict[str, Set[str]], opts: RenderOptions
) -> List[Tuple[str, List[str], int]]:
    """Normalize attribute values for rendering.

    Applies structural exclusions, static full-list attributes, and preview limits.
    Returns a list of tuples: (attribute name, list of values to show, extra count).
    """
    if not attr_values:
        return []
    excluded = opts.structural_value_exclude.get(node_name, set())
    static_attrs = opts.static_value_attrs.get(node_name, set())
    out: List[Tuple[str, List[str], int]] = []
    for attr in sorted(a for a in attr_values.keys() if a not in excluded):
        vals = sorted(list(attr_values[attr]))
        if attr in static_attrs or opts.values_preview_limit is None:
            show, extra = vals, 0
        else:
            limit = max(0, int(opts.values_preview_limit))
            show, extra = vals[:limit], max(0, len(vals) - min(len(vals), limit))
        out.append((attr, show, extra))
    return out


def build_label_parts(node) -> List[str]:
    """Create the display label lines for a node (name + attrs list)."""
    parts = [node.name]
    if getattr(node, "attrs", None):
        parts.append(f"attrs: {', '.join(sorted(node.attrs))}")
    return parts


class MermaidBackend:
    """Minimal backend writing Mermaid flowchart syntax."""

    def __init__(self):
        self.lines: List[str] = []
        self.node_ids: Dict[Tuple[str, ...], str] = {}
        self._id = 0

    def _next(self, prefix: str = "n") -> str:
        self._id += 1
        return f"{prefix}{self._id}"

    @staticmethod
    def _esc(text: str) -> str:
        return text.replace('"', "'")

    def begin(self):
        # Header and styles
        self.lines = [
            "flowchart TD",
            "classDef values fill:#e6e6fa,stroke:#b19cd9,stroke-width:1px,rx:6,ry:6;",
            "classDef leafgroup fill:#90ee90,stroke:#66bb66,stroke-width:1px,rx:6,ry:6;",
        ]
        self.node_ids.clear()
        self._id = 0

    def get_or_create_node(self, key: Tuple[str, ...], label_parts: List[str]) -> str:
        if key in self.node_ids:
            return self.node_ids[key]
        nid = self._next("n")
        self.node_ids[key] = nid
        label = self._esc("<br/>".join(label_parts))
        self.lines.append(f'{nid}["{label}"]')
        return nid

    def add_edge(self, a: str, b: str) -> None:
        # Solid arrows to values and children
        self.lines.append(f"{a} --> {b}")

    def add_values_node(
        self, parent_id: str, node_name: str, values: List[Tuple[str, List[str], int]]
    ) -> Optional[str]:
        if not values:
            return None
        vid = self._next("v")
        rows: List[str] = []
        for attr, show, extra in values:
            rows.append(f"<b>{self._esc(attr)}:</b>")
            for v in show:
                rows.append(f"&nbsp;&nbsp;{self._esc(str(v))}")
            if extra > 0:
                rows.append(f"&nbsp;&nbsp;… +{extra} more")
        label = "Values<br/>" + "<br/>".join(rows)
        self.lines.append(f'{vid}("{label}") ')
        self.add_edge(parent_id, vid)
        self.lines.append(f"class {vid} values;")
        return vid

    def add_leaf_group(self, parent_id: str, items: List[str]) -> Optional[str]:
        if not items:
            return None
        gid = self._next("lg")
        body = "<br/>".join(f"&nbsp;&nbsp;{self._esc(it)}" for it in items)
        label = f"Leaf children<br/>{body}"
        self.lines.append(f'{gid}("{label}") ')
        self.add_edge(parent_id, gid)
        self.lines.append(f"class {gid} leafgroup;")
        return gid

    def finish(self) -> str:
        return "\n".join(self.lines)


class GraphvizBackend:
    """Minimal backend writing Graphviz DOT syntax."""

    def __init__(self):
        self.lines: List[str] = []
        self.node_ids: Dict[Tuple[str, ...], str] = {}
        self._id = 0

    def _next(self, prefix: str = "n") -> str:
        self._id += 1
        return f"{prefix}{self._id}"

    @staticmethod
    def _esc(s: str) -> str:
        return s.replace('"', "'")

    def begin(self):
        # Header and base styles
        self.lines = [
            "digraph G {",
            "  rankdir=TB;",
            "  node [shape=box, style=rounded, fontname=Helvetica];",
            "  edge [fontname=Helvetica];",
        ]
        self.node_ids.clear()
        self._id = 0

    def _add_node(
        self,
        node_id: str,
        label: str,
        *,
        fill: Optional[str] = None,
        color: Optional[str] = None,
    ):
        # Add a DOT node with optional fill and border color
        attrs = [f'label="{self._esc(label)}"']
        style_parts = ["rounded"]
        if fill:
            style_parts.append("filled")
            attrs.append(f'fillcolor="{fill}"')
        if color:
            attrs.append(f'color="{color}"')
        attrs.append(f'style="{",".join(style_parts)}"')
        self.lines.append(f"  {node_id} [{', '.join(attrs)}];")

    def add_edge(self, a: str, b: str) -> None:
        self.lines.append(f"  {a} -> {b};")

    def get_or_create_node(self, key: Tuple[str, ...], label_parts: List[str]) -> str:
        if key in self.node_ids:
            return self.node_ids[key]
        nid = self._next("n")
        self.node_ids[key] = nid
        self._add_node(nid, "\n".join(label_parts))
        return nid

    def add_values_node(
        self, parent_id: str, node_name: str, values: List[Tuple[str, List[str], int]]
    ) -> Optional[str]:
        if not values:
            return None
        vid = self._next("v")
        rows: List[str] = ["Values"]
        for attr, show, extra in values:
            rows.append(f"{attr}:")
            for v in show:
                rows.append(f"  - {v}")
            if extra > 0:
                rows.append(f"  - … +{extra} more")
        self._add_node(vid, "\n".join(rows), fill="lavender", color="#b19cd9")
        self.add_edge(parent_id, vid)
        return vid

    def add_leaf_group(self, parent_id: str, items: List[str]) -> Optional[str]:
        if not items:
            return None
        gid = self._next("lg")
        label = "\n".join(["Leaf children"] + [f"  - {self._esc(it)}" for it in items])
        self._add_node(gid, label, fill="lightgreen", color="#66bb66")
        self.add_edge(parent_id, gid)
        return gid

    def finish(self) -> str:
        self.lines.append("}")
        return "\n".join(self.lines)


def render_with_backend(
    xml_path: str, opts: RenderOptions, backend: Union[MermaidBackend, GraphvizBackend]
) -> str:
    """Common, order-preserving traversal that drives a backend to render output.

    Walks the structural Node tree and delegates node creation, edges, values,
    and leaf grouping to the selected backend.
    """
    root = ET.parse(xml_path).getroot()
    schema = build_schema(root, opts)

    backend.begin()

    def walk(node, path: Tuple[str, ...], depth: int):
        if depth > opts.tree_max_depth:
            return
        # Create or reuse a display node for the current path
        nid = backend.get_or_create_node(path, build_label_parts(node))
        # Add values box under this node when present
        node_name = path[-1] if path else node.name
        values = compute_values_display(
            node_name, getattr(node, "attr_values", {}) or {}, opts
        )
        backend.add_values_node(nid, node_name, values)
        if depth == opts.tree_max_depth:
            return
        # Children, preserve order and optionally group multiple leaves
        children = list(getattr(node, "children", {}).items())
        if opts.group_leaves:
            leaf = [name for name, ch in children if not getattr(ch, "children", {})]
            non_leaf = [
                (name, ch) for name, ch in children if getattr(ch, "children", {})
            ]
            if len(leaf) > 1:
                backend.add_leaf_group(nid, leaf)
            else:
                for name in leaf:
                    cpath = (*path, name)
                    cid = backend.get_or_create_node(
                        cpath, build_label_parts(node.children[name])
                    )
                    backend.add_edge(nid, cid)
            for name, child in non_leaf:
                cpath = (*path, name)
                cid = backend.get_or_create_node(cpath, build_label_parts(child))
                backend.add_edge(nid, cid)
                walk(child, cpath, depth + 1)
        else:
            for name, child in children:
                cpath = (*path, name)
                cid = backend.get_or_create_node(cpath, build_label_parts(child))
                backend.add_edge(nid, cid)
                walk(child, cpath, depth + 1)

    # Traverse from root path
    walk(schema, (schema.name,), 0)
    return backend.finish()


# Mermaid renderer (refactored to shared backend)


def render_mermaid_flow(xml_path: str, opts: RenderOptions) -> str:
    """Render the structural tree as a Mermaid flowchart."""
    backend = MermaidBackend()
    return render_with_backend(xml_path, opts, backend)

# Graphviz renderer (refactored to shared backend)


def render_graphviz_dot(xml_path: str, opts: RenderOptions) -> str:
    """Render the structural tree as a Graphviz DOT description."""
    backend = GraphvizBackend()
    return render_with_backend(xml_path, opts, backend)