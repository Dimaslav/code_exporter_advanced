import os
import sys
import time
import re
from pathlib import Path

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *


# ------------------------ НАСТРОЙКИ ------------------------
DEFAULT_TEXT_EXTENSIONS = {
    # Web / JS / TS
    '.py', '.pyw', '.js', '.jsx', '.ts', '.tsx', '.html', '.htm', '.css', '.scss', '.sass',

    # C / C++ / C# / Java / Go / Rust / PHP / etc.
    '.java', '.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.cs', '.go', '.rs', '.rb', '.php',
    '.swift', '.kt', '.kts', '.m', '.mm',

    # Scripts / shell / automation
    '.sh', '.bash', '.bat', '.cmd', '.ps1', '.pl', '.pm', '.lua', '.sql', '.r', '.dart',
    '.nim', '.zig', '.odin', '.groovy', '.gradle',

    # Docs / data / configs
    '.md', '.markdown', '.txt', '.json', '.xml', '.yaml', '.yml', '.toml',
    '.ini', '.cfg', '.conf', '.log', '.csv', '.tsv', '.rst', '.tex', '.bib', '.adoc',

    # Assembly / hardware / low-level
    '.asm', '.s', '.inc', '.nasm', '.masm',
    '.v', '.sv', '.vh', '.vhd', '.vhdl',
    '.f', '.for', '.f90', '.f95', '.pas', '.pp', '.adb', '.ads',

    # Build / infra / misc
    '.cmake', '.mk', '.mak', '.proto', '.graphql', '.gql', '.patch', '.diff'
}

# Файлы без расширения или "особые" имена
DEFAULT_TEXT_FILENAMES = {
    'makefile', 'gnumakefile', 'dockerfile', 'jenkinsfile',
    'cmakelists.txt', 'readme', 'license', 'changelog', 'contributors',
    '.gitignore', '.dockerignore', '.editorconfig', '.env', '.env.example'
}

DEFAULT_IGNORED_DIRS = {
    '.git', '__pycache__', 'node_modules', '.venv', 'venv', 'env', 'dist', 'build',
    '.idea', '.vscode', '.vs', '.mypy_cache', '.pytest_cache', '.tox', '.eggs', 'egg-info'
}

LANG_MAP = {
    '.py': 'python', '.pyw': 'python',
    '.js': 'javascript', '.jsx': 'jsx',
    '.ts': 'typescript', '.tsx': 'tsx',
    '.html': 'html', '.htm': 'html',
    '.css': 'css', '.scss': 'scss', '.sass': 'sass',

    '.java': 'java', '.c': 'c', '.cpp': 'cpp', '.cc': 'cpp', '.cxx': 'cpp', '.h': 'c', '.hpp': 'cpp',
    '.cs': 'csharp', '.go': 'go', '.rs': 'rust', '.rb': 'ruby', '.php': 'php',
    '.swift': 'swift', '.kt': 'kotlin', '.kts': 'kotlin', '.m': 'objectivec', '.mm': 'objectivec',

    '.sh': 'bash', '.bash': 'bash', '.bat': 'bat', '.cmd': 'bat', '.ps1': 'powershell',
    '.pl': 'perl', '.pm': 'perl', '.lua': 'lua', '.sql': 'sql', '.r': 'r',
    '.dart': 'dart', '.nim': 'nim', '.zig': 'zig', '.odin': 'odin', '.groovy': 'groovy',

    '.md': 'markdown', '.markdown': 'markdown', '.txt': 'text', '.json': 'json', '.xml': 'xml',
    '.yaml': 'yaml', '.yml': 'yaml', '.toml': 'toml', '.ini': 'ini', '.cfg': 'ini', '.conf': 'ini',
    '.log': 'text', '.csv': 'csv', '.tsv': 'tsv', '.rst': 'restructuredtext', '.tex': 'tex', '.bib': 'bibtex',
    '.adoc': 'asciidoc',

    '.asm': 'asm', '.s': 'asm', '.inc': 'asm', '.nasm': 'asm', '.masm': 'asm',
    '.v': 'verilog', '.sv': 'systemverilog', '.vh': 'verilog', '.vhd': 'vhdl', '.vhdl': 'vhdl',
    '.f': 'fortran', '.for': 'fortran', '.f90': 'fortran', '.f95': 'fortran',
    '.pas': 'pascal', '.pp': 'pascal', '.adb': 'ada', '.ads': 'ada',

    '.cmake': 'cmake', '.mk': 'makefile', '.mak': 'makefile', '.proto': 'protobuf',
    '.graphql': 'graphql', '.gql': 'graphql', '.patch': 'diff', '.diff': 'diff'
}

SPECIAL_NAME_LANGS = {
    'makefile': 'makefile',
    'gnumakefile': 'makefile',
    'dockerfile': 'dockerfile',
    'jenkinsfile': 'groovy',
    'cmakelists.txt': 'cmake',
    'readme': 'markdown',
    'license': 'text',
    'changelog': 'text',
    'contributors': 'text',
    '.gitignore': 'text',
    '.dockerignore': 'text',
    '.editorconfig': 'ini',
    '.env': 'env',
    '.env.example': 'env'
}


def _split_tokens(text: str):
    return [t for t in re.split(r"[,\s;]+", (text or "").strip()) if t]


def normalize_extensions(text: str):
    result = set()
    for token in _split_tokens(text):
        token = token.strip().lower()
        if not token:
            continue
        if token == '*':
            result.add('*')
            continue
        if token.startswith('*.'):
            token = token[1:]
        elif not token.startswith('.'):
            token = '.' + token
        result.add(token)
    return result


def normalize_names(text: str):
    return {t.strip().lower() for t in _split_tokens(text) if t.strip()}


# ------------------------ ФОРМАТТЕР ------------------------
class ExportFormatter:
    @staticmethod
    def language_for(path: Path):
        name = path.name.lower()
        if name in SPECIAL_NAME_LANGS:
            return SPECIAL_NAME_LANGS[name]
        return LANG_MAP.get(path.suffix.lower(), path.suffix.lstrip('.').lower() or 'text')

    @staticmethod
    def header(rel_path, fmt):
        if fmt == "markdown":
            lang = ExportFormatter.language_for(rel_path)
            return f"# {rel_path}\n\n```{lang}\n"
        return f"===== Файл: {rel_path} =====\n"

    @staticmethod
    def footer(fmt):
        return "\n```\n\n" if fmt == "markdown" else "\n\n"

    @staticmethod
    def tree(selected_files, project_path, fmt):
        root = Path(project_path).resolve()
        if not selected_files:
            return "```text\n[Нет выбранных файлов]\n```" if fmt == "markdown" else "[Нет выбранных файлов]"

        lines = []
        tree = {}

        for f in sorted(selected_files):
            try:
                parts = f.relative_to(root).parts
            except Exception:
                continue

            cur = tree
            for p in parts[:-1]:
                cur = cur.setdefault(p, {})
            cur[parts[-1]] = None

        def walk(node, pref=""):
            items = sorted(node.items())
            for i, (k, v) in enumerate(items):
                is_last = i == len(items) - 1
                lines.append(f"{pref}{'└── ' if is_last else '├── '}{k}")
                if v is not None:
                    walk(v, pref + ('    ' if is_last else '│   '))

        walk(tree)
        tree_str = "\n".join(lines)
        return f"```text\n{tree_str}\n```" if fmt == "markdown" else tree_str

    @staticmethod
    def read_file(path):
        p = Path(path)
        for enc in ("utf-8-sig", "utf-8", "cp1251", "cp866"):
            try:
                return p.read_text(encoding=enc)
            except UnicodeDecodeError:
                continue
            except Exception:
                continue
        try:
            return p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            return "[Ошибка чтения файла]"

    @staticmethod
    def compose(selected_files, project_path, export_format, include_tree):
        root = Path(project_path).resolve()
        files = sorted({Path(f).resolve() for f in selected_files})

        total_chars = 0
        total_lines = 0
        parts = []

        if include_tree:
            if export_format == "markdown":
                parts.append("## Структура проекта\n\n")
            else:
                parts.append("PROJECT STRUCTURE:\n")
            parts.append(ExportFormatter.tree(files, root, export_format))
            parts.append("\n\n" + "=" * 60 + "\n\n")

        for idx, f in enumerate(files):
            try:
                rel = f.relative_to(root)
            except Exception:
                rel = f.name

            parts.append(ExportFormatter.header(rel, export_format))
            content = ExportFormatter.read_file(f)
            parts.append(content)
            parts.append(ExportFormatter.footer(export_format))

            total_chars += len(content)
            total_lines += content.count('\n') + (1 if content else 0)

        tokens = int(total_chars / 4)
        summary = (
            f"\nСтатистика:\n"
            f"Файлов: {len(files)}\n"
            f"Символов: {total_chars}\n"
            f"Строк: {total_lines}\n"
            f"Токенов (прим.): ~{tokens}\n"
        )
        parts.append("\n" + "=" * 60 + "\n")
        parts.append(summary)

        final_text = "".join(parts)
        stats = {
            "files": len(files),
            "chars": total_chars,
            "lines": total_lines,
            "tokens": tokens
        }
        return final_text, stats


# ------------------------ СИГНАЛЫ ------------------------
class WorkerSignals(QObject):
    finished = pyqtSignal()
    error = pyqtSignal(str)
    progress = pyqtSignal(int, int)
    log = pyqtSignal(str, str)
    tree_built = pyqtSignal(object, object)
    clipboard_ready = pyqtSignal(str)


# ------------------------ СКАНИРОВАНИЕ ------------------------
class ScanWorker(QRunnable):
    def __init__(self, project_path, extensions, ignored_dirs, include_hidden, recursive, max_size_mb):
        super().__init__()
        self.project_path = project_path
        self.extensions = normalize_extensions(extensions) or DEFAULT_TEXT_EXTENSIONS.copy()
        self.ignored_dirs = normalize_names(ignored_dirs) or DEFAULT_IGNORED_DIRS.copy()
        self.include_hidden = include_hidden
        self.recursive = recursive
        self.max_size_mb = max_size_mb
        self.signals = WorkerSignals()

    def _match_file(self, p: Path):
        name = p.name.lower()
        suffix = p.suffix.lower()
        if name in DEFAULT_TEXT_FILENAMES or name in SPECIAL_NAME_LANGS:
            return True
        return ('*' in self.extensions) or (suffix in self.extensions)

    @pyqtSlot()
    def run(self):
        try:
            root_dir = Path(self.project_path).resolve()
            max_bytes = int(self.max_size_mb * 1024 * 1024)
            files = []

            if self.recursive:
                for dirpath, dirnames, filenames in os.walk(root_dir):
                    if not self.include_hidden:
                        dirnames[:] = [d for d in dirnames if not d.startswith('.') and d.lower() not in self.ignored_dirs]
                    else:
                        dirnames[:] = [d for d in dirnames if d.lower() not in self.ignored_dirs]

                    for f in filenames:
                        if not self.include_hidden and f.startswith('.'):
                            continue

                        p = Path(dirpath) / f
                        if not self._match_file(p):
                            continue

                        try:
                            if p.stat().st_size > max_bytes:
                                self.signals.log.emit(f"Пропущен (размер): {p.relative_to(root_dir)}", "WARNING")
                                continue
                        except Exception:
                            pass

                        files.append(p)

            else:
                for p in root_dir.iterdir():
                    if not p.is_file():
                        continue
                    if not self.include_hidden and p.name.startswith('.'):
                        continue
                    if not self._match_file(p):
                        continue

                    try:
                        if p.stat().st_size > max_bytes:
                            self.signals.log.emit(f"Пропущен (размер): {p.name}", "WARNING")
                            continue
                    except Exception:
                        pass

                    files.append(p)

            files.sort()
            file_checked = {f: True for f in files}
            self.signals.tree_built.emit(files, file_checked)
            self.signals.log.emit(f"Найдено файлов: {len(files)}", "INFO")
            self.signals.finished.emit()

        except Exception as e:
            self.signals.error.emit(str(e))


# ------------------------ ЭКСПОРТ В ФАЙЛ ------------------------
class ExportWorker(QRunnable):
    def __init__(self, selected_files, project_path, output_path, export_format, include_tree, copy_to_clipboard):
        super().__init__()
        self.selected_files = selected_files
        self.project_path = project_path
        self.output_path = output_path
        self.export_format = export_format
        self.include_tree = include_tree
        self.copy_to_clipboard = copy_to_clipboard
        self.signals = WorkerSignals()

    @pyqtSlot()
    def run(self):
        try:
            final_text, stats = ExportFormatter.compose(
                self.selected_files,
                self.project_path,
                self.export_format,
                self.include_tree
            )

            out_path = Path(self.output_path)
            out_path.parent.mkdir(parents=True, exist_ok=True)

            with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
                f.write(final_text)

            self.signals.log.emit(
                f"Экспорт завершён: файлов={stats['files']}, символов={stats['chars']}, строк={stats['lines']}",
                "INFO"
            )

            if self.copy_to_clipboard:
                self.signals.clipboard_ready.emit(final_text)
                self.signals.log.emit("Содержимое скопировано в буфер", "INFO")

            self.signals.finished.emit()

        except Exception as e:
            self.signals.error.emit(str(e))


# ------------------------ КОПИРОВАНИЕ ТОЛЬКО В БУФЕР ------------------------
class CopyOnlyWorker(QRunnable):
    def __init__(self, selected_files, project_path, export_format, include_tree):
        super().__init__()
        self.selected_files = selected_files
        self.project_path = project_path
        self.export_format = export_format
        self.include_tree = include_tree
        self.signals = WorkerSignals()

    @pyqtSlot()
    def run(self):
        try:
            final_text, stats = ExportFormatter.compose(
                self.selected_files,
                self.project_path,
                self.export_format,
                self.include_tree
            )

            self.signals.clipboard_ready.emit(final_text)
            self.signals.log.emit(
                f"Скопировано в буфер: файлов={stats['files']}, символов={stats['chars']}, строк={stats['lines']}",
                "INFO"
            )
            self.signals.finished.emit()

        except Exception as e:
            self.signals.error.emit(str(e))


# ------------------------ ДЕРЕВО С "ЧЕКБОКСАМИ" ------------------------
class ModernTreeWidget(QTreeWidget):
    fileSelectionChanged = pyqtSignal(str, bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setHeaderLabels(["Имя", "Размер", "Тип"])
        self.setIndentation(20)
        self.setAlternatingRowColors(True)
        self.setUniformRowHeights(True)
        self.setStyleSheet("""
            QTreeWidget {
                background-color: #2b2b2b;
                color: #ffffff;
                alternate-background-color: #2a2a2a;
                outline: 0;
                font: 10pt "Segoe UI";
            }
            QTreeWidget::item {
                padding: 4px;
            }
            QTreeWidget::item:hover {
                background-color: #3a6ea5;
            }
            QTreeWidget::item:selected {
                background-color: #2c7da0;
            }
            QHeaderView::section {
                background-color: #3c3c3c;
                color: #ffffff;
                padding: 5px;
                border: none;
                font: bold 10pt "Segoe UI";
            }
        """)
        self.itemClicked.connect(self.on_item_clicked)

    def on_item_clicked(self, item, column):
        if column == 0:
            self.toggle_check(item)

    def toggle_check(self, item):
        current = bool(item.data(0, Qt.ItemDataRole.UserRole))
        new_state = not current
        item.setData(0, Qt.ItemDataRole.UserRole, new_state)

        if item.childCount() == 0:
            self._update_display(item, new_state)
            f_str = item.data(0, Qt.ItemDataRole.UserRole + 2)
            if f_str:
                self.fileSelectionChanged.emit(f_str, new_state)
        else:
            self._set_children_check(item, new_state)
            self._update_display(item, new_state)

    def _update_display(self, item, checked):
        base_name = item.data(0, Qt.ItemDataRole.UserRole + 1)
        if base_name is None:
            base_name = item.text(0).replace("📁 ", "").replace("☑ ", "").replace("☐ ", "").strip()

        check = "☑" if checked else "☐"
        if item.childCount() > 0:
            item.setText(0, f"📁 {check} {base_name}")
        else:
            item.setText(0, f"{check} {base_name}")

    def _set_children_check(self, parent, checked):
        for i in range(parent.childCount()):
            child = parent.child(i)
            child.setData(0, Qt.ItemDataRole.UserRole, checked)
            self._update_display(child, checked)

            if child.childCount() == 0:
                f_str = child.data(0, Qt.ItemDataRole.UserRole + 2)
                if f_str:
                    self.fileSelectionChanged.emit(f_str, checked)
            else:
                self._set_children_check(child, checked)

    def add_file(self, parent_item, name, size_str, ext, file_path, checked=True):
        item = QTreeWidgetItem(parent_item)
        item.setData(0, Qt.ItemDataRole.UserRole, checked)
        item.setData(0, Qt.ItemDataRole.UserRole + 1, name)
        item.setData(0, Qt.ItemDataRole.UserRole + 2, str(file_path))
        self._update_display(item, checked)
        item.setText(1, size_str)
        item.setText(2, ext)
        return item


# ------------------------ ГЛАВНОЕ ОКНО ------------------------
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("✨ Project Code Exporter — AI-ready (PyQt6)")
        self.setGeometry(100, 100, 1300, 850)
        self.setMinimumSize(1100, 700)
        self.setAcceptDrops(True)

        QApplication.setStyle("Fusion")
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor(43, 43, 43))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Base, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(45, 45, 45))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Text, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Button, QColor(60, 60, 60))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
        QApplication.setPalette(palette)

        self.threadpool = QThreadPool()
        self.all_files = []
        self.file_checked = {}

        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.search_timer.timeout.connect(self.apply_filter_debounced)

        self.init_ui()

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls and urls[0].isLocalFile():
                if os.path.isdir(urls[0].toLocalFile()):
                    event.acceptProposedAction()
                    return
        event.ignore()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls:
            folder = urls[0].toLocalFile()
            if os.path.isdir(folder):
                self.project_path_edit.setText(folder)
                self.scan_project()
                self.append_log(f"Папка загружена перетаскиванием: {folder}", "INFO")
                event.acceptProposedAction()
            else:
                event.ignore()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Верхняя панель
        top = QHBoxLayout()
        self.project_path_edit = QLineEdit()
        self.project_path_edit.setPlaceholderText("Перетащите папку сюда или выберите обзором...")
        top.addWidget(QLabel("Папка проекта:"))
        top.addWidget(self.project_path_edit)

        btn_browse = QPushButton("Обзор")
        btn_browse.clicked.connect(self.browse_project)
        top.addWidget(btn_browse)

        btn_scan = QPushButton("Сканировать")
        btn_scan.clicked.connect(self.scan_project)
        top.addWidget(btn_scan)

        layout.addLayout(top)

        # Фильтры
        self.filter_group = QGroupBox("⚙️ Фильтры и настройки")
        self.filter_group.setCheckable(True)
        self.filter_group.setChecked(True)
        self.filter_group.setStyleSheet(
            "QGroupBox { font: bold 11pt; border: 1px solid #555; border-radius: 5px; margin-top: 10px; } "
            "QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }"
        )

        filter_layout = QGridLayout(self.filter_group)

        filter_layout.addWidget(QLabel("Расширения:"), 0, 0)
        self.extensions_edit = QLineEdit(" ".join(sorted(DEFAULT_TEXT_EXTENSIONS)))
        filter_layout.addWidget(self.extensions_edit, 0, 1)

        filter_layout.addWidget(QLabel("Игнор. папки:"), 1, 0)
        self.ignored_edit = QLineEdit(" ".join(sorted(DEFAULT_IGNORED_DIRS)))
        filter_layout.addWidget(self.ignored_edit, 1, 1)

        self.include_hidden = QCheckBox("Включать скрытые")
        self.recursive = QCheckBox("Рекурсивно")
        self.recursive.setChecked(True)
        filter_layout.addWidget(self.include_hidden, 2, 0)
        filter_layout.addWidget(self.recursive, 2, 1)

        filter_layout.addWidget(QLabel("Макс. размер (МБ):"), 3, 0)
        self.max_size_spin = QDoubleSpinBox()
        self.max_size_spin.setRange(0.1, 1000)
        self.max_size_spin.setValue(10.0)
        filter_layout.addWidget(self.max_size_spin, 3, 1)

        filter_layout.addWidget(QLabel("Поиск:"), 4, 0)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Часть имени файла...")
        self.search_edit.textChanged.connect(self.on_search_changed)
        filter_layout.addWidget(self.search_edit, 4, 1)

        layout.addWidget(self.filter_group)

        # Сплиттер
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Левая панель
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.addWidget(QLabel("Файлы проекта (клик по ☐ для выбора)"))

        self.tree_widget = ModernTreeWidget()
        self.tree_widget.fileSelectionChanged.connect(self.on_file_selection_changed)
        left_layout.addWidget(self.tree_widget)

        btn_layout = QHBoxLayout()
        btn_select_all = QPushButton("✅ Выбрать всё")
        btn_select_all.clicked.connect(self.select_all)
        btn_deselect_all = QPushButton("❌ Снять всё")
        btn_deselect_all.clicked.connect(self.deselect_all)
        btn_expand_all = QPushButton("🔽 Развернуть всё")
        btn_expand_all.clicked.connect(lambda: self.tree_widget.expandAll())
        btn_layout.addWidget(btn_select_all)
        btn_layout.addWidget(btn_deselect_all)
        btn_layout.addWidget(btn_expand_all)
        left_layout.addLayout(btn_layout)

        splitter.addWidget(left_widget)

        # Правая панель
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.addWidget(QLabel("Предпросмотр файла"))

        self.preview_text = QPlainTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setFont(QFont("Consolas", 10))
        self.preview_text.setStyleSheet("background-color: #1e1e1e; color: #d4d4d4; border: 1px solid #555;")
        right_layout.addWidget(self.preview_text)

        right_layout.addWidget(QLabel("Журнал событий"))
        self.log_text = QPlainTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Segoe UI", 9))
        self.log_text.setStyleSheet("background-color: #1e1e1e; color: #cccccc; border: 1px solid #555;")
        self.log_text.document().setMaximumBlockCount(2000)
        right_layout.addWidget(self.log_text)

        splitter.addWidget(right_widget)
        splitter.setSizes([700, 500])
        layout.addWidget(splitter)

        # Нижняя панель
        bottom = QHBoxLayout()
        bottom.addWidget(QLabel("Выходной файл:"))

        self.output_edit = QLineEdit()
        bottom.addWidget(self.output_edit)

        btn_out = QPushButton("📁")
        btn_out.setFixedWidth(40)
        btn_out.clicked.connect(self.browse_output)
        bottom.addWidget(btn_out)

        bottom.addWidget(QLabel("Формат:"))
        self.format_combo = QComboBox()
        self.format_combo.addItems(["plain", "markdown"])
        bottom.addWidget(self.format_combo)

        self.include_tree_check = QCheckBox("Дерево проекта")
        self.include_tree_check.setChecked(True)
        bottom.addWidget(self.include_tree_check)

        self.copy_to_clipboard_check = QCheckBox("Копировать в буфер (при экспорте)")
        bottom.addWidget(self.copy_to_clipboard_check)

        btn_copy_only = QPushButton("📋 Копировать в буфер (без файла)")
        btn_copy_only.setStyleSheet("background-color: #4c9aff; font: bold 11pt;")
        btn_copy_only.clicked.connect(self.copy_only)
        bottom.addWidget(btn_copy_only)

        self.export_btn = QPushButton("✨ ЭКСПОРТ ✨")
        self.export_btn.setStyleSheet("background-color: #2c7da0; font: bold 12pt;")
        self.export_btn.clicked.connect(self.export_project)
        bottom.addWidget(self.export_btn)

        layout.addLayout(bottom)

        # Статус
        status_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        status_layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Готов")
        status_layout.addWidget(self.status_label)
        layout.addLayout(status_layout)

    # ------------------------ ДЕЙСТВИЯ ------------------------
    def browse_project(self):
        folder = QFileDialog.getExistingDirectory(self, "Выбрать папку проекта")
        if folder:
            self.project_path_edit.setText(folder)
            self.scan_project()

    def browse_output(self):
        init = self.output_edit.text().strip()
        if not init and self.project_path_edit.text().strip():
            ext = ".md" if self.format_combo.currentText() == "markdown" else ".txt"
            init = str(Path(self.project_path_edit.text().strip()) / f"project_export{ext}")

        f, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить как...",
            init,
            "Text/Markdown files (*.txt *.md);;All files (*)"
        )
        if f:
            self.output_edit.setText(f)

    def scan_project(self):
        if not self.project_path_edit.text().strip():
            QMessageBox.warning(self, "Внимание", "Выберите папку проекта")
            return

        self.tree_widget.clear()
        self.log_text.clear()
        self.preview_text.clear()
        self.progress_bar.setValue(0)
        self.status_label.setText("Сканирование...")
        self.export_btn.setEnabled(False)

        worker = ScanWorker(
            self.project_path_edit.text().strip(),
            self.extensions_edit.text(),
            self.ignored_edit.text(),
            self.include_hidden.isChecked(),
            self.recursive.isChecked(),
            self.max_size_spin.value()
        )
        worker.signals.log.connect(self.append_log)
        worker.signals.tree_built.connect(self.build_tree)
        worker.signals.error.connect(self.on_error)
        worker.signals.finished.connect(lambda: self.status_label.setText("Сканирование завершено"))
        self.threadpool.start(worker)

    def build_tree(self, files, file_checked):
        old_checked = getattr(self, 'file_checked', {})
        new_checked = {}

        for f in files:
            new_checked[f] = old_checked.get(f, True)

        self.file_checked = new_checked
        self.all_files = files

        self.tree_widget.clear()
        root_path = Path(self.project_path_edit.text()).resolve()

        root_item = QTreeWidgetItem(self.tree_widget)
        root_item.setText(0, root_path.name or str(root_path))
        root_item.setFirstColumnSpanned(True)
        root_item.setExpanded(True)

        node_map = {root_path: root_item}

        for f in files:
            try:
                rel = f.relative_to(root_path)
            except Exception:
                continue

            parts = rel.parts
            cur_path = root_path
            cur_item = root_item

            for part in parts[:-1]:
                cur_path = cur_path / part
                if cur_path not in node_map:
                    new_item = QTreeWidgetItem(cur_item)
                    new_item.setData(0, Qt.ItemDataRole.UserRole, True)
                    new_item.setData(0, Qt.ItemDataRole.UserRole + 1, part)
                    self.tree_widget._update_display(new_item, True)
                    new_item.setExpanded(True)
                    node_map[cur_path] = new_item
                cur_item = node_map[cur_path]

            try:
                size = f.stat().st_size
                size_str = f"{size/1024:.1f} KB" if size < 1024 * 1024 else f"{size/(1024*1024):.1f} MB"
            except Exception:
                size_str = "?"

            ext = f.suffix.lower() or "?"
            checked = self.file_checked.get(f, True)
            self.tree_widget.add_file(cur_item, f.name, size_str, ext, f, checked)

        self.tree_widget.expandAll()
        self.export_btn.setEnabled(True)
        self.status_label.setText(f"Найдено файлов: {len(files)}")

    def on_search_changed(self):
        self.search_timer.start(300)

    def apply_filter_debounced(self):
        pattern = self.search_edit.text().strip().lower()

        def show_all(item):
            item.setHidden(False)
            for i in range(item.childCount()):
                show_all(item.child(i))

        def filter_item(item):
            if item.childCount() == 0:
                name = item.data(0, Qt.ItemDataRole.UserRole + 1) or ""
                visible = pattern in name.lower()
                item.setHidden(not visible)
                return visible

            any_visible = False
            for i in range(item.childCount()):
                if filter_item(item.child(i)):
                    any_visible = True
            item.setHidden(not any_visible)
            return any_visible

        if not pattern:
            for i in range(self.tree_widget.topLevelItemCount()):
                show_all(self.tree_widget.topLevelItem(i))
            return

        root = self.tree_widget.topLevelItem(0)
        if root:
            filter_item(root)

    def on_tree_item_clicked(self, item, column):
        if column == 0 and item.childCount() == 0:
            file_path_str = item.data(0, Qt.ItemDataRole.UserRole + 2)
            if file_path_str:
                self.show_preview(Path(file_path_str))

    def show_preview(self, path):
        content = ExportFormatter.read_file(path)
        self.preview_text.setPlainText(content)

    def on_file_selection_changed(self, file_path_str, checked):
        self.file_checked[Path(file_path_str)] = checked

    def _set_recursive_check(self, item, checked):
        if item.childCount() == 0:
            item.setData(0, Qt.ItemDataRole.UserRole, checked)
            self.tree_widget._update_display(item, checked)
            f_str = item.data(0, Qt.ItemDataRole.UserRole + 2)
            if f_str:
                self.file_checked[Path(f_str)] = checked
        else:
            item.setData(0, Qt.ItemDataRole.UserRole, checked)
            self.tree_widget._update_display(item, checked)
            for i in range(item.childCount()):
                self._set_recursive_check(item.child(i), checked)

    def select_all(self):
        root = self.tree_widget.topLevelItem(0)
        if root:
            for i in range(root.childCount()):
                self._set_recursive_check(root.child(i), True)

    def deselect_all(self):
        root = self.tree_widget.topLevelItem(0)
        if root:
            for i in range(root.childCount()):
                self._set_recursive_check(root.child(i), False)

    def _get_selected_files(self):
        selected = []

        def collect(item):
            if item.childCount() == 0:
                if item.data(0, Qt.ItemDataRole.UserRole):
                    f_str = item.data(0, Qt.ItemDataRole.UserRole + 2)
                    if f_str:
                        selected.append(Path(f_str))
            else:
                for i in range(item.childCount()):
                    collect(item.child(i))

        root = self.tree_widget.topLevelItem(0)
        if root:
            collect(root)
        return selected

    def _ensure_output_path(self, out: str):
        out = out.strip()
        if not out:
            return out

        p = Path(out)
        if not p.suffix:
            p = p.with_suffix(".md" if self.format_combo.currentText() == "markdown" else ".txt")
        return str(p)

    def export_project(self):
        selected = self._get_selected_files()
        if not selected:
            QMessageBox.warning(self, "Внимание", "Не выбран ни один файл")
            return

        out = self._ensure_output_path(self.output_edit.text())
        if not out and self.project_path_edit.text().strip():
            ext = ".md" if self.format_combo.currentText() == "markdown" else ".txt"
            out = str(Path(self.project_path_edit.text().strip()) / f"project_export{ext}")
            self.output_edit.setText(out)

        if not out:
            QMessageBox.warning(self, "Внимание", "Укажите выходной файл")
            return

        try:
            total_size = sum(f.stat().st_size for f in selected if f.exists())
        except Exception:
            total_size = 0

        if total_size > 20 * 1024 * 1024:
            reply = QMessageBox.question(
                self,
                "Большой проект",
                f"Суммарный размер выбранных файлов: {total_size / (1024 * 1024):.1f} МБ.\n"
                "Копирование в буфер может быть медленным. Продолжить?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return

        self.progress_bar.setValue(0)
        self.status_label.setText("Экспорт...")
        self.export_btn.setEnabled(False)

        worker = ExportWorker(
            selected,
            self.project_path_edit.text().strip(),
            out,
            self.format_combo.currentText(),
            self.include_tree_check.isChecked(),
            self.copy_to_clipboard_check.isChecked()
        )
        worker.signals.log.connect(self.append_log)
        worker.signals.progress.connect(lambda cur, total: self.progress_bar.setValue(int(cur / total * 100)))
        worker.signals.error.connect(self.on_error)
        worker.signals.clipboard_ready.connect(lambda txt: QGuiApplication.clipboard().setText(txt))
        worker.signals.finished.connect(lambda: self.export_finished(out))
        self.threadpool.start(worker)

    def copy_only(self):
        selected = self._get_selected_files()
        if not selected:
            QMessageBox.warning(self, "Внимание", "Не выбран ни один файл")
            return

        try:
            total_size = sum(f.stat().st_size for f in selected if f.exists())
        except Exception:
            total_size = 0

        if total_size > 20 * 1024 * 1024:
            reply = QMessageBox.question(
                self,
                "Большой проект",
                f"Суммарный размер выбранных файлов: {total_size / (1024 * 1024):.1f} МБ.\n"
                "Копирование в буфер может быть медленным. Продолжить?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return

        self.progress_bar.setValue(0)
        self.status_label.setText("Копирование в буфер...")
        self.export_btn.setEnabled(False)

        worker = CopyOnlyWorker(
            selected,
            self.project_path_edit.text().strip(),
            self.format_combo.currentText(),
            self.include_tree_check.isChecked()
        )
        worker.signals.log.connect(self.append_log)
        worker.signals.error.connect(self.on_error)
        worker.signals.clipboard_ready.connect(lambda txt: QGuiApplication.clipboard().setText(txt))
        worker.signals.finished.connect(self.copy_finished)
        self.threadpool.start(worker)

    def copy_finished(self):
        self.status_label.setText("Готово (скопировано в буфер)")
        self.export_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        QMessageBox.information(self, "Успех", "Содержимое скопировано в буфер обмена")

    def export_finished(self, path):
        self.status_label.setText("Экспорт завершён")
        self.export_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        QMessageBox.information(self, "Готово", f"Экспорт завершён!\n{path}")

    def append_log(self, msg, level="INFO"):
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.appendPlainText(f"[{timestamp}] {level}: {msg}")

    def on_error(self, err_msg):
        QMessageBox.critical(self, "Ошибка", err_msg)
        self.status_label.setText("Ошибка")
        self.export_btn.setEnabled(True)
        self.progress_bar.setValue(0)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
