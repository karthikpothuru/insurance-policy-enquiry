"""Display installed runtime versions without reading provider credentials."""

import platform
from importlib.metadata import PackageNotFoundError, version

PACKAGES = (
    "langchain-core",
    "langchain-ollama",
    "langchain-google-genai",
    "langchain-openai",
    "sentence-transformers",
    "chromadb",
    "faiss-cpu",
    "streamlit",
    "pytest",
    "ruff",
)

print(platform.platform(), platform.python_version())
missing = []
for package in PACKAGES:
    try:
        print(package, version(package))
    except PackageNotFoundError:
        missing.append(package)
if missing:
    print("Missing:", ", ".join(missing))
raise SystemExit(int(bool(missing)))
