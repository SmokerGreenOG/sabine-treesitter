"""
Sabine TreeSitter Plugin — Universal code parser.
Implements the SabineToolPlugin protocol.
Signed: SmokerGreenOG
"""
from pathlib import Path

from sabine_tool_api import (
    ToolMetadata, ToolRequest, ToolResult, ToolStatus,
    ExternalDependency, InstallationMode, SabineToolPlugin,
)

_TREESITTER_DEP = ExternalDependency(
    dependency_id="tree-sitter-languages",
    display_name="Tree-Sitter Languages",
    executable_names=(),
    supported_versions=">=0.21.0",
    installation_mode=InstallationMode.MANAGED_PYTHON_ENV,
    official_sources=("https://pypi.org/project/tree-sitter-languages/",),
)

METADATA = ToolMetadata(
    tool_id="treesitter",
    display_name="Tree-Sitter Code Parser",
    plugin_version="1.0.0",
    operations=("parse", "find_functions", "find_classes", "supported_languages", "version"),
    supported_platforms=("windows", "linux", "macos"),
    requires_network=False,
    executes_external_code=False,
    dependencies=(_TREESITTER_DEP,),
)


def probe() -> ToolStatus:
    """Check whether tree-sitter is importable."""
    try:
        import tree_sitter_languages
        return ToolStatus(
            dependency_id="tree-sitter-languages",
            available=True,
            path=None,
            version=getattr(tree_sitter_languages, "__version__", "installed"),
            supported=True,
        )
    except ImportError:
        return ToolStatus(
            dependency_id="tree-sitter-languages",
            available=False,
            reason="tree-sitter-languages not installed. Run: pip install tree-sitter-languages",
        )


def execute(request: ToolRequest) -> ToolResult:
    """Dispatch an operation to the appropriate handler."""
    status = probe()
    if not status.available:
        return ToolResult(
            success=False, tool_id="treesitter", operation=request.operation,
            error_code="TOOL_UNAVAILABLE",
            error_message=status.reason or "tree-sitter not installed",
        )

    if request.operation == "parse":
        return _parse(request)
    elif request.operation == "find_functions":
        return _find_functions_op(request)
    elif request.operation == "find_classes":
        return _find_classes_op(request)
    elif request.operation == "supported_languages":
        return _supported_languages_op(request)
    elif request.operation == "version":
        return _get_version()
    return ToolResult(
        success=False, tool_id="treesitter", operation=request.operation,
        error_code="UNKNOWN_OPERATION",
        error_message=f"Unknown operation: {request.operation}",
    )


def _parse(request: ToolRequest) -> ToolResult:
    from sabine_treesitter.wrapper import parse as ts_parse
    code = request.arguments.get("code", "")
    language = request.arguments.get("language", "python")
    if not code:
        return ToolResult(
            success=False, tool_id="treesitter", operation="parse",
            error_code="INVALID_INPUT", error_message="No code provided",
        )
    result = ts_parse(code, language=language)
    if result.get("success"):
        return ToolResult(
            success=True, tool_id="treesitter", operation="parse",
            data={"language": language, "node_count": result.get("node_count", 0)},
        )
    return ToolResult(
        success=False, tool_id="treesitter", operation="parse",
        error_code="EXECUTION_ERROR",
        error_message=result.get("error", "Parse failed"),
    )


def _find_functions_op(request: ToolRequest) -> ToolResult:
    from sabine_treesitter.wrapper import find_functions as ts_find_functions
    code = request.arguments.get("code", "")
    language = request.arguments.get("language", "python")
    if not code:
        return ToolResult(
            success=False, tool_id="treesitter", operation="find_functions",
            error_code="INVALID_INPUT", error_message="No code provided",
        )
    functions = ts_find_functions(code, language=language)
    return ToolResult(
        success=True, tool_id="treesitter", operation="find_functions",
        data={"language": language, "functions": functions, "count": len(functions)},
    )


def _find_classes_op(request: ToolRequest) -> ToolResult:
    from sabine_treesitter.wrapper import find_classes as ts_find_classes
    code = request.arguments.get("code", "")
    language = request.arguments.get("language", "python")
    if not code:
        return ToolResult(
            success=False, tool_id="treesitter", operation="find_classes",
            error_code="INVALID_INPUT", error_message="No code provided",
        )
    classes = ts_find_classes(code, language=language)
    return ToolResult(
        success=True, tool_id="treesitter", operation="find_classes",
        data={"language": language, "classes": classes, "count": len(classes)},
    )


def _supported_languages_op(request: ToolRequest) -> ToolResult:
    from sabine_treesitter.wrapper import supported_languages as ts_supported
    langs = ts_supported()
    return ToolResult(
        success=True, tool_id="treesitter", operation="supported_languages",
        data={"languages": langs, "count": len(langs)},
    )


def _get_version() -> ToolResult:
    from sabine_treesitter.wrapper import version as ts_version
    return ToolResult(
        success=True, tool_id="treesitter", operation="version",
        data={"version": ts_version()},
    )


def cancel(request_id: str) -> bool:
    return False


def cleanup() -> None:
    pass


# ─── Plugin class (entry-point factory) ───

class TreeSitterPlugin:
    """SabineToolPlugin implementation for Tree-Sitter code parser."""

    metadata: ToolMetadata = METADATA

    def probe(self) -> ToolStatus:
        return probe()

    def execute(self, request: ToolRequest) -> ToolResult:
        return execute(request)

    def cancel(self, request_id: str) -> bool:
        return cancel(request_id)

    def cleanup(self) -> None:
        cleanup()


def create_plugin() -> TreeSitterPlugin:
    """Entry-point factory. Returns a configured TreeSitterPlugin instance."""
    return TreeSitterPlugin()
