# sabine-treesitter

<p align="center">
  <strong>Code Parser (tree-sitter wrapper)</strong><br>
  <em>Part of the Sabine Core 10-Tool Suite by SmokerGreenOG</em>
</p>

---

## 📋 Overview

Sabine Core — Code parser (tree-sitter wrapper). Parse 50+ programming languages to AST for syntax-aware analysis.

- **Version**: 1.0.0
- **Type**: External Tool Wrapper
- **License**: MIT
- **Author**: SmokerGreenOG

---

## 🚀 Installation

```bash
# Install directly
pip install -e .

# Or with uv (recommended)
uv pip install -e .
```

## 🔧 Usage

```python
from importlib.metadata import entry_points

# Discover the plugin
for ep in entry_points(group="sabine_core.tools"):
    if ep.name == "sabine-treesitter":
        plugin = ep.load()()
        break

# Probe tool availability
status = plugin.probe()
print(f"Available: {status.available}, Version: {status.version}")

# Execute a scan
result = plugin.execute(request)
```

---

## 🛡️ Security

See [SECURITY.md](SECURITY.md) for full security policy.

---

## 📄 License

MIT — See [LICENSE](LICENSE) for details.

---

<p align="center">
  <em>Made with ❤️ by SmokerGreenOG — Part of the Sabine Core Tool Suite</em>
</p>
