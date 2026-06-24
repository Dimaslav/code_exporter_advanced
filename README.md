# Project Code Exporter

A fast, lightweight desktop application for exporting source code into a single AI-ready document.

Project Code Exporter helps you prepare software projects for ChatGPT, GPT-5, Claude, Gemini, DeepSeek, and other large language models by collecting selected source files, generating a project tree, and exporting everything as plain text or Markdown.

Built with PyQt6.

---

## Features

### 📂 Project Scanning

- Recursive project scanning
- Drag & Drop support
- Custom file extension filtering
- Ignore specific directories
- Hidden file support
- Maximum file size limit
- Automatic binary file detection
- Safe symbolic link handling (`followlinks=False`)

Automatically recognizes common project files such as:

- Makefile
- Dockerfile
- CMakeLists.txt
- README
- LICENSE
- .env
- .gitignore
- .editorconfig
- and more

---

## ✅ File Selection

- Tree view of the project
- Native Qt checkboxes
- Partial folder selection
- Select All / Deselect All
- Automatic restoration of selected files
- Folder state persistence between sessions

---

## 🔍 Search

Search by:

- filename
- folder name
- relative project path

Examples:

```
main.py
```

```
src/api
```

```
controllers
```

---

## 👀 File Preview

- Instant preview
- Read-only viewer
- Multiple encoding support
- Binary file detection
- Large file protection
- UTF-8
- UTF-16
- CP1251
- CP866

---

## 📝 Export Formats

### Plain Text

```text
===== File: src/main.py =====

...
```

### Markdown

````markdown
# src/main.py

```python
...
```
````

Language identifiers are automatically detected for syntax highlighting.

---

## 🌳 Project Tree

Optionally include the project structure before exported files.

Example:

```text
src
├── main.py
├── api
│   ├── routes.py
│   └── auth.py
└── utils.py
```

---

## 📋 Clipboard Support

- Export directly to a file
- Export and automatically copy to clipboard
- Copy only (without creating a file)

---

## 📊 Export Statistics

Displays:

- Number of files
- Character count
- Line count
- Estimated token count

If the optional `tiktoken` package is installed, token estimation uses OpenAI's tokenizer for improved accuracy.

---

## 🌍 Localization

The application supports:

- 🇬🇧 English
- 🇷🇺 Russian

Features:

- Automatic language detection from the operating system
- Language switching without restarting
- Localized interface
- Localized exported documents
- Localized logs and messages

---

## 💾 Persistent Settings

The application automatically remembers:

- Last project
- Export location
- Export format
- Interface language
- Search text
- Scan settings
- Selected files
- Expanded folders
- File filters
- Ignored directories

---

## 🚀 Performance

Designed for medium and large projects.

Features include:

- Multi-threaded scanning
- Multi-threaded exporting
- Streaming file reading
- Streaming file writing
- Progress reporting
- Large project warnings
- Efficient tree filtering

---

## Supported Languages

Automatic Markdown syntax highlighting supports many languages, including:

- Python
- JavaScript
- TypeScript
- HTML
- CSS / SCSS
- Java
- C
- C++
- C#
- Go
- Rust
- PHP
- Ruby
- Kotlin
- Swift
- Bash
- PowerShell
- SQL
- Lua
- Dart
- JSON
- YAML
- XML
- TOML
- INI
- Markdown
- Makefile
- Dockerfile
- CMake
- GraphQL
- Verilog
- VHDL
- Pascal
- Ada
- Fortran
- and many more

---

## Installation

Requires:

- Python 3.10+
- PyQt6

Install dependencies:

```bash
pip install PyQt6
```

Optional (recommended):

```bash
pip install tiktoken
```

---

## Running

```bash
python main.py
```

---

## Usage

1. Select a project folder.
2. Click Scan.
3. Choose the files you want to export.
4. Select the output format.
5. Optionally include the project tree.
6. Export to a file or copy directly to the clipboard.

---

## Architecture

```
MainWindow
├── ProjectTreeWidget
├── ScanWorker
├── ExportWorker
├── CopyOnlyWorker
├── ExportFormatter
└── WorkerSignals
```

The application uses:

- PyQt6
- QRunnable
- QThreadPool
- QSettings
- Streaming file processing
- Background workers
- Automatic language detection

---

## Screenshots

Add screenshots here.

Example:

```
docs/
├── main-window.png
├── project-tree.png
└── export-example.png
```

---

## Limitations

- Clipboard export requires building the full document in memory.
- Token count is approximate when `tiktoken` is not installed.
- Extremely large projects may require significant RAM when copying directly to the clipboard.

---

## License

This project is open source.

Feel free to use, modify, and distribute it under the terms of your preferred license.
