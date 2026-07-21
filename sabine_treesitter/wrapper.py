"""
Sabine TreeSitter — Universal code parser
==========================================
Parses source code into AST using tree-sitter.
Requires: pip install tree-sitter tree-sitter-languages
"""

from pathlib import Path
from typing import Optional

try:
    import tree_sitter_languages
    HAS_TREESITTER = True
except ImportError:
    HAS_TREESITTER = False

_SUPPORTED = [
    "python", "javascript", "typescript", "java", "kotlin",
    "c", "cpp", "csharp", "go", "rust", "ruby", "php",
    "swift", "bash", "html", "css", "json", "yaml", "xml",
    "markdown", "sql", "lua", "dart",
]

_parsers = {}
def _get_parser(lang: str):
    """Get or create a parser for the given language."""
    if lang not in _parsers:
        if not HAS_TREESITTER:
            raise ImportError("tree-sitter-languages not installed. pip install tree-sitter-languages")
        try:
            _parsers[lang] = tree_sitter_languages.get_parser(lang)
        except TypeError as e:
            raise RuntimeError(
                f"tree-sitter version mismatch. tree-sitter-languages {tree_sitter_languages.__version__} "
                f"is incompatible with tree-sitter. Fix: pip install 'tree-sitter<0.22' tree-sitter-languages"
            ) from e
    return _parsers[lang]


def parse(code: str, language: str = "python") -> dict:
    """Parse source code → AST tree."""
    if not HAS_TREESITTER:
        return {"success": False, "error": "tree-sitter not installed"}
    try:
        parser = _get_parser(language)
        tree = parser.parse(code.encode("utf-8"))
        root = tree.root_node

        def node_to_dict(node) -> dict:
            d = {"type": node.type, "start": (node.start_point.row, node.start_point.column),
                 "end": (node.end_point.row, node.end_point.column)}
            if 0 < node.child_count < 100:
                d["children"] = [node_to_dict(c) for c in node.children]
            if node.is_named:
                text = code[node.start_byte:node.end_byte]
                if len(text) < 200:
                    d["text"] = text
            return d

        return {"success": True, "language": language, "tree": node_to_dict(root),
                "node_count": _count_nodes(root)}
    except Exception as e:
        return {"success": False, "error": str(e)}


def _count_nodes(node) -> int:
    count = 1
    for child in node.children:
        count += _count_nodes(child)
    return count


def find_functions(code: str, language: str = "python") -> list:
    """Extract all function/method definitions from source code."""
    if not HAS_TREESITTER:
        return []
    try:
        parser = _get_parser(language)
        tree = parser.parse(code.encode("utf-8"))

        func_types = {
            "python": ["function_definition"],
            "javascript": ["function_declaration", "method_definition", "arrow_function"],
            "java": ["method_declaration", "constructor_declaration"],
            "kotlin": ["function_declaration"],
            "go": ["function_declaration", "method_declaration"],
            "rust": ["function_item"],
        }
        target_types = func_types.get(language, ["function_definition"])
        functions = []

        def walk(node):
            if node.type in target_types:
                name_node = node.child_by_field_name("name")
                name = code[name_node.start_byte:name_node.end_byte] if name_node else "anonymous"
                functions.append({"name": name, "line": node.start_point.row + 1, "type": node.type})
            for child in node.children:
                walk(child)

        walk(tree.root_node)
        return functions
    except Exception:
        return []


def find_classes(code: str, language: str = "python") -> list:
    """Extract all class definitions."""
    if not HAS_TREESITTER:
        return []
    try:
        parser = _get_parser(language)
        tree = parser.parse(code.encode("utf-8"))
        classes = []
        def walk(node):
            if node.type == "class_definition":
                name_node = node.child_by_field_name("name")
                name = code[name_node.start_byte:name_node.end_byte] if name_node else "anonymous"
                classes.append({"name": name, "line": node.start_point.row + 1})
            for child in node.children:
                walk(child)
        walk(tree.root_node)
        return classes
    except Exception:
        return []


def supported_languages() -> list:
    return _SUPPORTED


def version() -> str:
    if HAS_TREESITTER:
        try:
            import tree_sitter
            return getattr(tree_sitter, "__version__", "0.21.x")
        except Exception:
            pass
    return "not installed"
