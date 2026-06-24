import codecs
import os
import sys
import time
import re
from pathlib import Path

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

try:
    import tiktoken
except ImportError:
    tiktoken = None


# ------------------------ НАСТРОЙКИ ------------------------
APP_ORG = "ProjectCodeExporter"
APP_NAME = "ProjectCodeExporter"

MAX_PREVIEW_BYTES = 1024 * 1024
LARGE_OPERATION_WARN_BYTES = 20 * 1024 * 1024


I18N = {
    "ru": {
        "app_title": "✨ Project Code Exporter — AI-ready (PyQt6)",
        "language_label": "Язык:",
        "lang_ru_name": "Русский",
        "lang_en_name": "Английский",

        "project_folder_label": "Папка проекта:",
        "project_placeholder": "Перетащите папку сюда или выберите через обзор...",
        "browse": "Обзор",
        "scan": "Сканировать",

        "filters_group": "⚙️ Фильтры и настройки",
        "extensions_label": "Расширения:",
        "ignored_dirs_label": "Игнор. папки:",
        "include_hidden": "Включать скрытые",
        "recursive": "Рекурсивно",
        "max_size_mb_label": "Макс. размер (МБ):",
        "search_label": "Поиск:",
        "search_placeholder": "Часть имени файла или папки...",
        "auto_scan": "Автоскан последнего проекта",

        "files_caption": "Файлы проекта (чекбокс — выбор, клик — предпросмотр)",
        "preview_caption": "Предпросмотр файла",
        "log_caption": "Журнал событий",

        "output_file_label": "Выходной файл:",
        "format_label": "Формат:",
        "format_plain": "Обычный текст",
        "format_markdown": "Markdown",
        "tree_project": "Дерево проекта",
        "copy_to_clipboard": "Копировать в буфер (при экспорте)",
        "copy_only": "📋 Копировать в буфер (без файла)",
        "export": "✨ ЭКСПОРТ ✨",

        "select_all": "✅ Выбрать всё",
        "deselect_all": "❌ Снять всё",
        "expand_all": "🔽 Развернуть всё",

        "choose_folder": "Выбрать папку проекта",
        "save_as": "Сохранить как...",
        "file_dialog_filter": "Текст/Markdown файлы (*.txt *.md);;Все файлы (*)",

        "warning_title": "Внимание",
        "info_title": "Информация",
        "success_title": "Успех",
        "error_title": "Ошибка",
        "large_project_title": "Большой проект",

        "warn_choose_folder": "Выберите папку проекта",
        "warn_dir_not_exists": "Указанная папка не существует",
        "warn_no_file_selected": "Не выбран ни один файл",
        "warn_set_output": "Укажите выходной файл",
        "warning_large_text": (
            "Суммарный размер выбранных файлов: {size_mb:.1f} МБ.\n"
            "{op} может быть медленным. Продолжить?"
        ),
        "op_export": "Экспорт",
        "op_copy": "Копирование в буфер",

        "scan_started_log": "Начато сканирование проекта",
        "auto_scan_log": "Автоматическое сканирование последнего проекта",
        "folder_drop_log": "Папка загружена перетаскиванием: {folder}",
        "skipped_size": "Пропущен (размер): {path}",
        "found_files": "Найдено файлов: {count}",

        "scan_started_status": "Сканирование...",
        "scan_finished_status": "Сканирование завершено",
        "scan_done_status": "Найдено файлов: {count}",
        "export_status": "Экспорт...",
        "copy_status": "Копирование в буфер...",
        "export_finished_status": "Экспорт завершён",
        "copy_finished_status": "Готово (скопировано в буфер)",
        "ready_status": "Готов",
        "error_status": "Ошибка",

        "export_done_log": "Экспорт завершён: файлов={files}, символов={chars}, строк={lines}",
        "copy_done_log": "Скопировано в буфер: файлов={files}, символов={chars}, строк={lines}",
        "copy_failed_log": "Не удалось скопировать в буфер: {error}",
        "clipboard_copy_done_log": "Содержимое скопировано в буфер обмена",

        "export_success": "Экспорт завершён!\n{path}",
        "copy_success": "Содержимое скопировано в буфер обмена",

        "structure_heading": "Структура проекта",
        "project_structure": "СТРУКТУРА ПРОЕКТА:",
        "no_selected_files": "[Нет выбранных файлов]",
        "stats_heading": "Статистика:",
        "files_count": "Файлов",
        "chars_count": "Символов",
        "lines_count": "Строк",
        "tokens_count": "Токенов (прим.)",

        "binary_file": "[Бинарный файл]",
        "preview_too_large": "[Предпросмотр отключён: файл слишком большой]",
        "file_not_found": "[Файл не найден]",
        "size_label": "Размер",

        "file_header_plain": "===== Файл: {path} =====",
        "tree_header_name": "Имя",
        "tree_header_size": "Размер",
        "tree_header_type": "Тип",
    },

    "en": {
        "app_title": "✨ Project Code Exporter — AI-ready (PyQt6)",
        "language_label": "Language:",
        "lang_ru_name": "Russian",
        "lang_en_name": "English",

        "project_folder_label": "Project folder:",
        "project_placeholder": "Drag a folder here or choose it via Browse...",
        "browse": "Browse",
        "scan": "Scan",

        "filters_group": "⚙️ Filters and settings",
        "extensions_label": "Extensions:",
        "ignored_dirs_label": "Ignored folders:",
        "include_hidden": "Include hidden",
        "recursive": "Recursive",
        "max_size_mb_label": "Max size (MB):",
        "search_label": "Search:",
        "search_placeholder": "Part of file or folder name...",
        "auto_scan": "Auto-scan last project",

        "files_caption": "Project files (checkbox — selection, click — preview)",
        "preview_caption": "File preview",
        "log_caption": "Event log",

        "output_file_label": "Output file:",
        "format_label": "Format:",
        "format_plain": "Plain text",
        "format_markdown": "Markdown",
        "tree_project": "Project tree",
        "copy_to_clipboard": "Copy to clipboard (on export)",
        "copy_only": "📋 Copy to clipboard (no file)",
        "export": "✨ EXPORT ✨",

        "select_all": "✅ Select all",
        "deselect_all": "❌ Clear selection",
        "expand_all": "🔽 Expand all",

        "choose_folder": "Choose project folder",
        "save_as": "Save as...",
        "file_dialog_filter": "Text/Markdown files (*.txt *.md);;All files (*)",

        "warning_title": "Warning",
        "info_title": "Information",
        "success_title": "Success",
        "error_title": "Error",
        "large_project_title": "Large project",

        "warn_choose_folder": "Please choose a project folder",
        "warn_dir_not_exists": "The specified folder does not exist",
        "warn_no_file_selected": "No file selected",
        "warn_set_output": "Please specify an output file",
        "warning_large_text": (
            "Selected files total size: {size_mb:.1f} MB.\n"
            "{op} may be slow. Continue?"
        ),
        "op_export": "Export",
        "op_copy": "Copy to clipboard",

        "scan_started_log": "Started project scan",
        "auto_scan_log": "Auto-scanning last project",
        "folder_drop_log": "Folder loaded by drag & drop: {folder}",
        "skipped_size": "Skipped (size): {path}",
        "found_files": "Found files: {count}",

        "scan_started_status": "Scanning...",
        "scan_finished_status": "Scan finished",
        "scan_done_status": "Found files: {count}",
        "export_status": "Exporting...",
        "copy_status": "Copying to clipboard...",
        "export_finished_status": "Export finished",
        "copy_finished_status": "Done (copied to clipboard)",
        "ready_status": "Ready",
        "error_status": "Error",

        "export_done_log": "Export completed: files={files}, chars={chars}, lines={lines}",
        "copy_done_log": "Copied to clipboard: files={files}, chars={chars}, lines={lines}",
        "copy_failed_log": "Could not copy to clipboard: {error}",
        "clipboard_copy_done_log": "Content copied to clipboard",

        "export_success": "Export completed!\n{path}",
        "copy_success": "Content copied to clipboard",

        "structure_heading": "Project structure",
        "project_structure": "PROJECT STRUCTURE:",
        "no_selected_files": "[No selected files]",
        "stats_heading": "Statistics:",
        "files_count": "Files",
        "chars_count": "Characters",
        "lines_count": "Lines",
        "tokens_count": "Tokens (approx.)",

        "binary_file": "[Binary file]",
        "preview_too_large": "[Preview disabled: file too large]",
        "file_not_found": "[File not found]",
        "size_label": "Size",

        "file_header_plain": "===== File: {path} =====",
        "tree_header_name": "Name",
        "tree_header_size": "Size",
        "tree_header_type": "Type",
    }
}

DEFAULT_TEXT_EXTENSIONS = {
    '.py', '.pyw', '.js', '.jsx', '.ts', '.tsx', '.html', '.htm', '.css', '.scss', '.sass',
    '.java', '.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.cs', '.go', '.rs', '.rb', '.php',
    '.swift', '.kt', '.kts', '.m', '.mm',
    '.sh', '.bash', '.bat', '.cmd', '.ps1', '.pl', '.pm', '.lua', '.sql', '.r', '.dart',
    '.nim', '.zig', '.odin', '.groovy', '.gradle',
    '.md', '.markdown', '.txt', '.json', '.xml', '.yaml', '.yml', '.toml',
    '.ini', '.cfg', '.conf', '.log', '.csv', '.tsv', '.rst', '.tex', '.bib', '.adoc',
    '.asm', '.s', '.inc', '.nasm', '.masm',
    '.v', '.sv', '.vh', '.vhd', '.vhdl',
    '.f', '.for', '.f90', '.f95', '.pas', '.pp', '.adb', '.ads',
    '.cmake', '.mk', '.mak', '.proto', '.graphql', '.gql', '.patch', '.diff', '.ld'
}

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

ROLE_KIND = int(Qt.ItemDataRole.UserRole)
ROLE_BASE_NAME = ROLE_KIND + 1
ROLE_PATH = ROLE_KIND + 2
ROLE_REL_PATH = ROLE_KIND + 3


def default_lang():
    return "ru" if QLocale.system().name().lower().startswith("ru") else "en"


def T(lang: str, key: str, **kwargs):
    table = I18N.get(lang, I18N["en"])
    text = table.get(key, I18N["en"].get(key, I18N["ru"].get(key, key)))
    return text.format(**kwargs) if kwargs else text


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


def format_size(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.1f} MB"


def get_token_encoder():
    if tiktoken is None:
        return None
    try:
        return tiktoken.get_encoding("cl100k_base")
    except Exception:
        pass
    try:
        return tiktoken.encoding_for_model("gpt-4o-mini")
    except Exception:
        return None


# ------------------------ ФОРМАТТЕР ------------------------
class ExportFormatter:
    @staticmethod
    def language_for(path: Path):
        p = Path(path)
        name = p.name.lower()
        if name in SPECIAL_NAME_LANGS:
            return SPECIAL_NAME_LANGS[name]
        return LANG_MAP.get(p.suffix.lower(), p.suffix.lstrip('.').lower() or 'text')

    @staticmethod
    def header(rel_path, fmt, lang):
        rel_str = str(rel_path)
        if fmt == "markdown":
            code_lang = ExportFormatter.language_for(rel_path)
            return f"# {rel_str}\n\n```{code_lang}\n"
        return T(lang, "file_header_plain", path=rel_str) + "\n"

    @staticmethod
    def footer(fmt):
        return "\n```\n\n" if fmt == "markdown" else "\n\n"

    @staticmethod
    def tree(selected_files, project_path, fmt, lang):
        root = Path(project_path).resolve()
        if not selected_files:
            msg = T(lang, "no_selected_files")
            return f"```text\n{msg}\n```" if fmt == "markdown" else msg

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
    def detect_encoding_from_sample(sample: bytes):
        if not sample:
            return "utf-8"
        if b"\x00" in sample:
            return None
        if sample.startswith(codecs.BOM_UTF8):
            return "utf-8-sig"
        if sample.startswith(codecs.BOM_UTF16_LE) or sample.startswith(codecs.BOM_UTF16_BE):
            return "utf-16"

        for enc in ("utf-8", "cp1251", "cp866"):
            try:
                sample.decode(enc)
                return enc
            except UnicodeDecodeError:
                continue

        return "latin-1"

    @staticmethod
    def iter_file_text(path: Path, lang: str):
        p = Path(path)
        try:
            with p.open("rb") as f:
                sample = f.read(4096)
        except Exception:
            yield T(lang, "file_not_found")
            return

        enc = ExportFormatter.detect_encoding_from_sample(sample)
        if enc is None:
            yield T(lang, "binary_file")
            return

        try:
            with p.open("r", encoding=enc, errors="replace") as f:
                while True:
                    chunk = f.read(65536)
                    if not chunk:
                        break
                    yield chunk
        except Exception:
            try:
                with p.open("rb") as f:
                    while True:
                        chunk = f.read(65536)
                        if not chunk:
                            break
                        yield chunk.decode("utf-8", errors="replace")
            except Exception:
                yield T(lang, "file_not_found")

    @staticmethod
    def read_preview(path, lang, max_bytes=MAX_PREVIEW_BYTES):
        p = Path(path)
        try:
            with p.open("rb") as f:
                data = f.read(max_bytes)
        except Exception:
            return T(lang, "file_not_found")

        enc = ExportFormatter.detect_encoding_from_sample(data)
        if enc is None:
            return T(lang, "binary_file")

        try:
            return data.decode(enc, errors="replace")
        except Exception:
            return data.decode("utf-8", errors="replace")

    @staticmethod
    def build_export(selected_files, project_path, export_format, include_tree, writer, lang, progress_callback=None):
        root = Path(project_path).resolve()
        files = sorted({Path(f).resolve() for f in selected_files if Path(f).exists()})

        total_content_chars = 0
        total_content_lines = 0
        total_written_chars = 0
        total_written_tokens = 0
        total_files = len(files)

        encoder = get_token_encoder()

        def write(text: str):
            nonlocal total_written_chars, total_written_tokens
            if not text:
                return
            writer(text)
            total_written_chars += len(text)
            if encoder is not None:
                try:
                    total_written_tokens += len(encoder.encode(text))
                except Exception:
                    pass

        if include_tree:
            if export_format == "markdown":
                write(f"## {T(lang, 'structure_heading')}\n\n")
            else:
                write(T(lang, "project_structure") + "\n")
            write(ExportFormatter.tree(files, root, export_format, lang))
            write("\n\n" + "=" * 60 + "\n\n")

        for index, f in enumerate(files, start=1):
            try:
                rel = f.relative_to(root)
            except Exception:
                rel = f.name

            write(ExportFormatter.header(rel, export_format, lang))

            file_chars = 0
            newline_count = 0
            last_char = ""

            for chunk in ExportFormatter.iter_file_text(f, lang):
                write(chunk)
                file_chars += len(chunk)
                newline_count += chunk.count("\n")
                if chunk:
                    last_char = chunk[-1]

            write(ExportFormatter.footer(export_format))

            total_content_chars += file_chars
            if file_chars > 0:
                total_content_lines += newline_count + (0 if last_char == "\n" else 1)

            if progress_callback and total_files:
                progress_callback(index, total_files)

        if encoder is None:
            total_written_tokens = int(total_written_chars / 4)

        summary = (
            f"\n{T(lang, 'stats_heading')}\n"
            f"{T(lang, 'files_count')}: {len(files)}\n"
            f"{T(lang, 'chars_count')}: {total_content_chars}\n"
            f"{T(lang, 'lines_count')}: {total_content_lines}\n"
            f"{T(lang, 'tokens_count')}: ~{total_written_tokens}\n"
        )
        write("\n" + "=" * 60 + "\n")
        write(summary)

        return {
            "files": len(files),
            "chars": total_content_chars,
            "lines": total_content_lines,
            "tokens": total_written_tokens
        }

    @staticmethod
    def compose_text(selected_files, project_path, export_format, include_tree, lang, progress_callback=None):
        parts = []
        stats = ExportFormatter.build_export(
            selected_files,
            project_path,
            export_format,
            include_tree,
            writer=parts.append,
            lang=lang,
            progress_callback=progress_callback
        )
        return "".join(parts), stats


# ------------------------ СИГНАЛЫ ------------------------
class WorkerSignals(QObject):
    finished = pyqtSignal()
    error = pyqtSignal(str)
    progress = pyqtSignal(int, int)
    log = pyqtSignal(str, str)
    tree_built = pyqtSignal(object, object, object)
    clipboard_ready = pyqtSignal(str)


# ------------------------ СКАНИРОВАНИЕ ------------------------
class ScanWorker(QRunnable):
    def __init__(self, project_path, extensions, ignored_dirs, include_hidden, recursive, max_size_mb, lang):
        super().__init__()
        self.project_path = project_path
        self.extensions = normalize_extensions(extensions) or DEFAULT_TEXT_EXTENSIONS.copy()
        self.ignored_dirs = normalize_names(ignored_dirs) or DEFAULT_IGNORED_DIRS.copy()
        self.include_hidden = include_hidden
        self.recursive = recursive
        self.max_size_mb = max_size_mb
        self.lang = lang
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
                for dirpath, dirnames, filenames in os.walk(root_dir, followlinks=False):
                    if not self.include_hidden:
                        dirnames[:] = [
                            d for d in dirnames
                            if not d.startswith('.') and d.lower() not in self.ignored_dirs
                        ]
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
                                self.signals.log.emit(
                                    T(self.lang, "skipped_size", path=str(p.relative_to(root_dir))),
                                    "WARNING"
                                )
                                continue
                        except Exception:
                            pass

                        try:
                            files.append(p.resolve())
                        except Exception:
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
                            self.signals.log.emit(
                                T(self.lang, "skipped_size", path=p.name),
                                "WARNING"
                            )
                            continue
                    except Exception:
                        pass

                    try:
                        files.append(p.resolve())
                    except Exception:
                        files.append(p)

            files = sorted(files)
            file_checked = {f: True for f in files}
            self.signals.tree_built.emit(files, file_checked, root_dir)
            self.signals.log.emit(T(self.lang, "found_files", count=len(files)), "INFO")
            self.signals.finished.emit()

        except Exception as e:
            self.signals.error.emit(str(e))


# ------------------------ ЭКСПОРТ В ФАЙЛ ------------------------
class ExportWorker(QRunnable):
    def __init__(self, selected_files, project_path, output_path, export_format, include_tree, copy_to_clipboard, lang):
        super().__init__()
        self.selected_files = selected_files
        self.project_path = project_path
        self.output_path = output_path
        self.export_format = export_format
        self.include_tree = include_tree
        self.copy_to_clipboard = copy_to_clipboard
        self.lang = lang
        self.signals = WorkerSignals()

    @pyqtSlot()
    def run(self):
        try:
            out_path = Path(self.output_path)
            out_path.parent.mkdir(parents=True, exist_ok=True)

            with open(out_path, "w", encoding="utf-8", newline="\n") as f:
                stats = ExportFormatter.build_export(
                    self.selected_files,
                    self.project_path,
                    self.export_format,
                    self.include_tree,
                    writer=f.write,
                    lang=self.lang,
                    progress_callback=lambda cur, total: self.signals.progress.emit(cur, total)
                )

            self.signals.log.emit(
                T(self.lang, "export_done_log", files=stats["files"], chars=stats["chars"], lines=stats["lines"]),
                "INFO"
            )

            if self.copy_to_clipboard:
                try:
                    final_text = out_path.read_text(encoding="utf-8", errors="replace")
                    self.signals.clipboard_ready.emit(final_text)
                    self.signals.log.emit(T(self.lang, "clipboard_copy_done_log"), "INFO")
                except Exception as e:
                    self.signals.log.emit(T(self.lang, "copy_failed_log", error=str(e)), "WARNING")

            self.signals.finished.emit()

        except Exception as e:
            self.signals.error.emit(str(e))


# ------------------------ КОПИРОВАНИЕ ТОЛЬКО В БУФЕР ------------------------
class CopyOnlyWorker(QRunnable):
    def __init__(self, selected_files, project_path, export_format, include_tree, lang):
        super().__init__()
        self.selected_files = selected_files
        self.project_path = project_path
        self.export_format = export_format
        self.include_tree = include_tree
        self.lang = lang
        self.signals = WorkerSignals()

    @pyqtSlot()
    def run(self):
        try:
            final_text, stats = ExportFormatter.compose_text(
                self.selected_files,
                self.project_path,
                self.export_format,
                self.include_tree,
                lang=self.lang,
                progress_callback=lambda cur, total: self.signals.progress.emit(cur, total)
            )

            self.signals.clipboard_ready.emit(final_text)
            self.signals.log.emit(
                T(self.lang, "copy_done_log", files=stats["files"], chars=stats["chars"], lines=stats["lines"]),
                "INFO"
            )
            self.signals.finished.emit()

        except Exception as e:
            self.signals.error.emit(str(e))


# ------------------------ ДЕРЕВО С ЧЕКБОКСАМИ ------------------------
class ProjectTreeWidget(QTreeWidget):
    fileSelectionChanged = pyqtSignal(str, bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._bulk_update = False

        self.setIndentation(20)
        self.setAlternatingRowColors(True)
        self.setUniformRowHeights(True)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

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

        self.itemChanged.connect(self._on_item_changed)

    def add_root(self, name, path):
        item = QTreeWidgetItem(self)
        item.setText(0, f"📁 {name}")
        item.setFirstColumnSpanned(True)
        item.setExpanded(True)
        item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
        item.setData(0, ROLE_KIND, "root")
        item.setData(0, ROLE_BASE_NAME, name)
        item.setData(0, ROLE_PATH, str(path))
        item.setData(0, ROLE_REL_PATH, "")
        item.setToolTip(0, str(path))
        font = item.font(0)
        font.setBold(True)
        item.setFont(0, font)
        return item

    def add_folder(self, parent_item, name, path, rel_path="", checked=True):
        item = QTreeWidgetItem(parent_item)
        item.setText(0, f"📁 {name}")
        item.setFlags(
            item.flags()
            | Qt.ItemFlag.ItemIsUserCheckable
            | Qt.ItemFlag.ItemIsEnabled
            | Qt.ItemFlag.ItemIsSelectable
        )
        item.setCheckState(0, Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
        item.setData(0, ROLE_KIND, "dir")
        item.setData(0, ROLE_BASE_NAME, name)
        item.setData(0, ROLE_PATH, str(path))
        item.setData(0, ROLE_REL_PATH, str(rel_path))
        item.setToolTip(0, str(path))
        return item

    def add_file(self, parent_item, name, size_str, ext, file_path, rel_path="", checked=True):
        item = QTreeWidgetItem(parent_item)
        item.setText(0, name)
        item.setText(1, size_str)
        item.setText(2, ext)
        item.setFlags(
            item.flags()
            | Qt.ItemFlag.ItemIsUserCheckable
            | Qt.ItemFlag.ItemIsEnabled
            | Qt.ItemFlag.ItemIsSelectable
        )
        item.setCheckState(0, Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
        item.setData(0, ROLE_KIND, "file")
        item.setData(0, ROLE_BASE_NAME, name)
        item.setData(0, ROLE_PATH, str(file_path))
        item.setData(0, ROLE_REL_PATH, str(rel_path))
        item.setToolTip(0, str(file_path))
        return item

    def _on_item_changed(self, item, column):
        if self._bulk_update or column != 0:
            return

        if not (item.flags() & Qt.ItemFlag.ItemIsUserCheckable):
            return

        state = item.checkState(0)

        self._bulk_update = True
        try:
            with QSignalBlocker(self):
                if item.childCount() > 0 and state in (Qt.CheckState.Checked, Qt.CheckState.Unchecked):
                    self._set_descendants_state(item, state)

                self._update_ancestor_states(item.parent())
        finally:
            self._bulk_update = False

        if item.childCount() == 0:
            f_str = item.data(0, ROLE_PATH)
            if f_str:
                self.fileSelectionChanged.emit(f_str, state == Qt.CheckState.Checked)
        else:
            self._emit_leaf_states(item)

    def _set_descendants_state(self, item, state):
        if item.flags() & Qt.ItemFlag.ItemIsUserCheckable:
            item.setCheckState(0, state)

        for i in range(item.childCount()):
            child = item.child(i)
            self._set_descendants_state(child, state)

    def _update_ancestor_states(self, item):
        while item is not None:
            if item.childCount() == 0:
                item = item.parent()
                continue

            states = [item.child(i).checkState(0) for i in range(item.childCount())]

            if all(s == Qt.CheckState.Checked for s in states):
                new_state = Qt.CheckState.Checked
            elif all(s == Qt.CheckState.Unchecked for s in states):
                new_state = Qt.CheckState.Unchecked
            else:
                new_state = Qt.CheckState.PartiallyChecked

            if item.flags() & Qt.ItemFlag.ItemIsUserCheckable:
                item.setCheckState(0, new_state)

            item = item.parent()

    def _emit_leaf_states(self, item):
        if item.childCount() == 0:
            f_str = item.data(0, ROLE_PATH)
            if f_str:
                self.fileSelectionChanged.emit(
                    f_str,
                    item.checkState(0) == Qt.CheckState.Checked
                )
            return

        for i in range(item.childCount()):
            self._emit_leaf_states(item.child(i))

    def set_subtree_checked(self, item, checked):
        state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked

        self._bulk_update = True
        try:
            with QSignalBlocker(self):
                self._set_descendants_state(item, state)
                self._update_ancestor_states(item.parent())
        finally:
            self._bulk_update = False

        self._emit_leaf_states(item)

    def recalculate_branch_states(self, item):
        if item.childCount() == 0:
            return item.checkState(0)

        child_states = [self.recalculate_branch_states(item.child(i)) for i in range(item.childCount())]

        if all(s == Qt.CheckState.Checked for s in child_states):
            state = Qt.CheckState.Checked
        elif all(s == Qt.CheckState.Unchecked for s in child_states):
            state = Qt.CheckState.Unchecked
        else:
            state = Qt.CheckState.PartiallyChecked

        if item.flags() & Qt.ItemFlag.ItemIsUserCheckable:
            item.setCheckState(0, state)

        return state


# ------------------------ ГЛАВНОЕ ОКНО ------------------------
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.lang = default_lang()
        self._loading_settings = False
        self._status_key = "ready_status"
        self._status_args = {}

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

        self.settings = QSettings(APP_ORG, APP_NAME)
        self.threadpool = QThreadPool()
        self._workers = set()

        self.all_files = []
        self.file_checked = {}
        self.saved_unchecked_paths = set()
        self.saved_expanded_paths = set()

        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.search_timer.timeout.connect(self.apply_filter_debounced)

        self.init_ui()
        self.load_settings()

    # ------------------------ HELPERS ------------------------
    def t(self, key, **kwargs):
        return T(self.lang, key, **kwargs)

    def set_status(self, key, **kwargs):
        self._status_key = key
        self._status_args = kwargs
        self.status_label.setText(self.t(key, **kwargs))

    def refresh_status(self):
        self.status_label.setText(self.t(self._status_key, **self._status_args))

    def _set_combo_by_data(self, combo: QComboBox, data):
        idx = combo.findData(data)
        if idx >= 0:
            combo.blockSignals(True)
            combo.setCurrentIndex(idx)
            combo.blockSignals(False)

    def _rebuild_language_combo(self):
        current = self.lang_combo.currentData()
        self.lang_combo.blockSignals(True)
        self.lang_combo.clear()
        self.lang_combo.addItem(self.t("lang_ru_name"), "ru")
        self.lang_combo.addItem(self.t("lang_en_name"), "en")
        idx = self.lang_combo.findData(current if current is not None else self.lang)
        if idx < 0:
            idx = self.lang_combo.findData(self.lang)
        self.lang_combo.setCurrentIndex(max(idx, 0))
        self.lang_combo.blockSignals(False)

    def _rebuild_format_combo(self):
        current = self.format_combo.currentData()
        self.format_combo.blockSignals(True)
        self.format_combo.clear()
        self.format_combo.addItem(self.t("format_plain"), "plain")
        self.format_combo.addItem(self.t("format_markdown"), "markdown")
        idx = self.format_combo.findData(current if current is not None else "plain")
        if idx < 0:
            idx = self.format_combo.findData("plain")
        self.format_combo.setCurrentIndex(max(idx, 0))
        self.format_combo.blockSignals(False)

    def current_format(self):
        data = self.format_combo.currentData()
        return data if data in ("plain", "markdown") else "plain"

    def _track_worker(self, worker):
        self._workers.add(worker)

        def cleanup(*args):
            self._workers.discard(worker)

        worker.signals.finished.connect(cleanup)
        worker.signals.error.connect(cleanup)

    def _selected_total_size(self, files):
        try:
            return sum(f.stat().st_size for f in files if f.exists())
        except Exception:
            return 0

    def _confirm_large_operation(self, selected_files, operation_name):
        total_size = self._selected_total_size(selected_files)
        if total_size > LARGE_OPERATION_WARN_BYTES:
            reply = QMessageBox.question(
                self,
                self.t("large_project_title"),
                self.t(
                    "warning_large_text",
                    size_mb=total_size / (1024 * 1024),
                    op=operation_name
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            return reply == QMessageBox.StandardButton.Yes
        return True

    def _default_output_path(self):
        project = self.project_path_edit.text().strip()
        if not project:
            return ""
        ext = ".md" if self.current_format() == "markdown" else ".txt"
        return str(Path(project) / f"project_export{ext}")

    def _collect_tree_state(self):
        unchecked_paths = [str(p) for p, checked in self.file_checked.items() if not checked]
        expanded_paths = []

        root = self.tree_widget.topLevelItem(0)

        def walk(item):
            path_str = str(item.data(0, ROLE_PATH) or "")
            if item.childCount() > 0 and item.isExpanded() and path_str:
                expanded_paths.append(path_str)
            for i in range(item.childCount()):
                walk(item.child(i))

        if root:
            walk(root)

        return unchecked_paths, expanded_paths

    def _restore_expanded_state(self):
        root = self.tree_widget.topLevelItem(0)
        if not root:
            return

        root.setExpanded(True)

        def walk(item):
            path_str = str(item.data(0, ROLE_PATH) or "")
            if path_str and path_str in self.saved_expanded_paths:
                item.setExpanded(True)
            for i in range(item.childCount()):
                walk(item.child(i))

        walk(root)

    # ------------------------ LOCALIZATION ------------------------
    def set_language(self, lang):
        if lang not in I18N:
            lang = default_lang()
        self.lang = lang
        self.retranslate_ui()

    def retranslate_ui(self):
        self.setWindowTitle(self.t("app_title"))

        self.lbl_project_path.setText(self.t("project_folder_label"))
        self.project_path_edit.setPlaceholderText(self.t("project_placeholder"))
        self.browse_btn.setText(self.t("browse"))
        self.scan_btn.setText(self.t("scan"))

        self.filter_group.setTitle(self.t("filters_group"))
        self.lbl_extensions.setText(self.t("extensions_label"))
        self.lbl_ignored.setText(self.t("ignored_dirs_label"))
        self.include_hidden.setText(self.t("include_hidden"))
        self.recursive.setText(self.t("recursive"))
        self.lbl_max_size.setText(self.t("max_size_mb_label"))
        self.lbl_search.setText(self.t("search_label"))
        self.search_edit.setPlaceholderText(self.t("search_placeholder"))
        self.auto_scan_check.setText(self.t("auto_scan"))

        self.lbl_files_caption.setText(self.t("files_caption"))
        self.lbl_preview.setText(self.t("preview_caption"))
        self.lbl_log.setText(self.t("log_caption"))

        self.lbl_output.setText(self.t("output_file_label"))
        self.lbl_format.setText(self.t("format_label"))
        self.include_tree_check.setText(self.t("tree_project"))
        self.copy_to_clipboard_check.setText(self.t("copy_to_clipboard"))
        self.copy_only_btn.setText(self.t("copy_only"))
        self.export_btn.setText(self.t("export"))

        self.btn_select_all.setText(self.t("select_all"))
        self.btn_deselect_all.setText(self.t("deselect_all"))
        self.btn_expand_all.setText(self.t("expand_all"))

        self.lbl_language.setText(self.t("language_label"))

        self.tree_widget.setHeaderLabels([
            self.t("tree_header_name"),
            self.t("tree_header_size"),
            self.t("tree_header_type")
        ])

        self._rebuild_language_combo()
        self._rebuild_format_combo()
        self.refresh_status()

        if not self.output_edit.text().strip() and self.project_path_edit.text().strip():
            self.output_edit.setText(self._default_output_path())

    # ------------------------ UI ------------------------
    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Верхняя панель
        top = QHBoxLayout()
        self.lbl_project_path = QLabel()
        top.addWidget(self.lbl_project_path)

        self.project_path_edit = QLineEdit()
        self.project_path_edit.setPlaceholderText(self.t("project_placeholder"))
        top.addWidget(self.project_path_edit)

        self.browse_btn = QPushButton()
        self.browse_btn.clicked.connect(self.browse_project)
        top.addWidget(self.browse_btn)

        self.scan_btn = QPushButton()
        self.scan_btn.clicked.connect(self.scan_project)
        top.addWidget(self.scan_btn)

        self.lbl_language = QLabel()
        top.addWidget(self.lbl_language)

        self.lang_combo = QComboBox()
        self.lang_combo.addItem(self.t("lang_ru_name"), "ru")
        self.lang_combo.addItem(self.t("lang_en_name"), "en")
        self.lang_combo.currentIndexChanged.connect(self.on_language_changed)
        top.addWidget(self.lang_combo)

        layout.addLayout(top)

        # Фильтры
        self.filter_group = QGroupBox()
        self.filter_group.setCheckable(True)
        self.filter_group.setChecked(True)
        self.filter_group.setStyleSheet(
            "QGroupBox { font: bold 11pt; border: 1px solid #555; border-radius: 5px; margin-top: 10px; } "
            "QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }"
        )

        filter_layout = QGridLayout(self.filter_group)

        self.lbl_extensions = QLabel()
        filter_layout.addWidget(self.lbl_extensions, 0, 0)
        self.extensions_edit = QLineEdit(" ".join(sorted(DEFAULT_TEXT_EXTENSIONS)))
        filter_layout.addWidget(self.extensions_edit, 0, 1)

        self.lbl_ignored = QLabel()
        filter_layout.addWidget(self.lbl_ignored, 1, 0)
        self.ignored_edit = QLineEdit(" ".join(sorted(DEFAULT_IGNORED_DIRS)))
        filter_layout.addWidget(self.ignored_edit, 1, 1)

        self.include_hidden = QCheckBox()
        self.recursive = QCheckBox()
        self.recursive.setChecked(True)
        filter_layout.addWidget(self.include_hidden, 2, 0)
        filter_layout.addWidget(self.recursive, 2, 1)

        self.lbl_max_size = QLabel()
        filter_layout.addWidget(self.lbl_max_size, 3, 0)
        self.max_size_spin = QDoubleSpinBox()
        self.max_size_spin.setRange(0.1, 1000)
        self.max_size_spin.setValue(10.0)
        filter_layout.addWidget(self.max_size_spin, 3, 1)

        self.lbl_search = QLabel()
        filter_layout.addWidget(self.lbl_search, 4, 0)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText(self.t("search_placeholder"))
        self.search_edit.textChanged.connect(self.on_search_changed)
        filter_layout.addWidget(self.search_edit, 4, 1)

        self.auto_scan_check = QCheckBox()
        filter_layout.addWidget(self.auto_scan_check, 5, 0, 1, 2)

        layout.addWidget(self.filter_group)

        # Сплиттер
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Левая панель
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        self.lbl_files_caption = QLabel()
        left_layout.addWidget(self.lbl_files_caption)

        self.tree_widget = ProjectTreeWidget()
        self.tree_widget.fileSelectionChanged.connect(self.on_file_selection_changed)
        self.tree_widget.currentItemChanged.connect(self.on_tree_current_item_changed)
        left_layout.addWidget(self.tree_widget)

        btn_layout = QHBoxLayout()
        self.btn_select_all = QPushButton()
        self.btn_select_all.clicked.connect(self.select_all)
        self.btn_deselect_all = QPushButton()
        self.btn_deselect_all.clicked.connect(self.deselect_all)
        self.btn_expand_all = QPushButton()
        self.btn_expand_all.clicked.connect(lambda: self.tree_widget.expandAll())
        btn_layout.addWidget(self.btn_select_all)
        btn_layout.addWidget(self.btn_deselect_all)
        btn_layout.addWidget(self.btn_expand_all)
        left_layout.addLayout(btn_layout)

        splitter.addWidget(left_widget)

        # Правая панель
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        self.lbl_preview = QLabel()
        right_layout.addWidget(self.lbl_preview)

        self.preview_text = QPlainTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setFont(QFont("Consolas", 10))
        self.preview_text.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.preview_text.setStyleSheet("background-color: #1e1e1e; color: #d4d4d4; border: 1px solid #555;")
        right_layout.addWidget(self.preview_text)

        self.lbl_log = QLabel()
        right_layout.addWidget(self.lbl_log)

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
        self.lbl_output = QLabel()
        bottom.addWidget(self.lbl_output)

        self.output_edit = QLineEdit()
        bottom.addWidget(self.output_edit)

        btn_out = QPushButton("📁")
        btn_out.setFixedWidth(40)
        btn_out.clicked.connect(self.browse_output)
        bottom.addWidget(btn_out)

        self.lbl_format = QLabel()
        bottom.addWidget(self.lbl_format)

        self.format_combo = QComboBox()
        self.format_combo.addItem(self.t("format_plain"), "plain")
        self.format_combo.addItem(self.t("format_markdown"), "markdown")
        self.format_combo.currentIndexChanged.connect(self.on_format_changed)
        bottom.addWidget(self.format_combo)

        self.include_tree_check = QCheckBox()
        self.include_tree_check.setChecked(True)
        bottom.addWidget(self.include_tree_check)

        self.copy_to_clipboard_check = QCheckBox()
        bottom.addWidget(self.copy_to_clipboard_check)

        self.copy_only_btn = QPushButton()
        self.copy_only_btn.setStyleSheet("background-color: #4c9aff; font: bold 11pt;")
        self.copy_only_btn.clicked.connect(self.copy_only)
        bottom.addWidget(self.copy_only_btn)

        self.export_btn = QPushButton()
        self.export_btn.setStyleSheet("background-color: #2c7da0; font: bold 12pt;")
        self.export_btn.clicked.connect(self.export_project)
        bottom.addWidget(self.export_btn)

        layout.addLayout(bottom)

        # Статус
        status_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        status_layout.addWidget(self.progress_bar)

        self.status_label = QLabel()
        status_layout.addWidget(self.status_label)
        layout.addLayout(status_layout)

        self._set_combo_by_data(self.lang_combo, self.lang)
        self._set_combo_by_data(self.format_combo, "plain")

        self.retranslate_ui()
        self.set_status("ready_status")

    # ------------------------ EVENTS ------------------------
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
                if not self.output_edit.text().strip():
                    self.output_edit.setText(self._default_output_path())
                self.scan_project()
                self.append_log(self.t("folder_drop_log", folder=folder), "INFO")
                event.acceptProposedAction()
            else:
                event.ignore()

    # ------------------------ SETTINGS ------------------------
    def _settings_bool(self, key, default=False):
        value = self.settings.value(key, default)
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.lower() in ("1", "true", "yes", "on")
        return bool(value)

    def _settings_list(self, key):
        value = self.settings.value(key, [])
        if value is None:
            return []
        if isinstance(value, str):
            return [t for t in re.split(r"[,\n;]+", value) if t.strip()]
        try:
            return [str(v) for v in list(value)]
        except TypeError:
            return [str(value)]

    def load_settings(self):
        self._loading_settings = True
        try:
            geom = self.settings.value("geometry")
            if geom is not None:
                self.restoreGeometry(geom)

            saved_lang = self.settings.value("language", default_lang())
            if saved_lang not in I18N:
                saved_lang = default_lang()
            self.lang = saved_lang

            self.project_path_edit.setText(self.settings.value("project_path", ""))
            self.output_edit.setText(self.settings.value("output_path", ""))

            self.include_tree_check.setChecked(self._settings_bool("include_tree", True))
            self.copy_to_clipboard_check.setChecked(self._settings_bool("copy_to_clipboard", False))
            self.include_hidden.setChecked(self._settings_bool("include_hidden", False))
            self.recursive.setChecked(self._settings_bool("recursive", True))
            self.filter_group.setChecked(self._settings_bool("filters_enabled", True))
            self.auto_scan_check.setChecked(self._settings_bool("auto_scan_last_project", True))

            self.extensions_edit.setText(self.settings.value("extensions", " ".join(sorted(DEFAULT_TEXT_EXTENSIONS))))
            self.ignored_edit.setText(self.settings.value("ignored_dirs", " ".join(sorted(DEFAULT_IGNORED_DIRS))))
            self.search_edit.setText(self.settings.value("search_text", ""))

            try:
                self.max_size_spin.setValue(float(self.settings.value("max_size_mb", 10.0)))
            except (TypeError, ValueError):
                self.max_size_spin.setValue(10.0)

            saved_format = self.settings.value("format", "plain")
            if saved_format not in ("plain", "markdown"):
                saved_format = "plain"

            self._set_combo_by_data(self.lang_combo, self.lang)
            self._set_combo_by_data(self.format_combo, saved_format)

            unchecked_paths = self._settings_list("unchecked_paths")
            self.saved_unchecked_paths = {str(Path(p).resolve()) for p in unchecked_paths}

            expanded_paths = self._settings_list("expanded_paths")
            self.saved_expanded_paths = {str(Path(p).resolve()) for p in expanded_paths}

            if not self.output_edit.text().strip() and self.project_path_edit.text().strip():
                self.output_edit.setText(self._default_output_path())

        finally:
            self._loading_settings = False

        self.retranslate_ui()

        project = self.project_path_edit.text().strip()
        if self.auto_scan_check.isChecked() and project and Path(project).is_dir():
            self.append_log(self.t("auto_scan_log"), "INFO")
            QTimer.singleShot(0, self.scan_project)

    def save_settings(self):
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("project_path", self.project_path_edit.text())
        self.settings.setValue("output_path", self.output_edit.text())
        self.settings.setValue("format", self.current_format())
        self.settings.setValue("language", self.lang)

        self.settings.setValue("include_tree", self.include_tree_check.isChecked())
        self.settings.setValue("copy_to_clipboard", self.copy_to_clipboard_check.isChecked())
        self.settings.setValue("include_hidden", self.include_hidden.isChecked())
        self.settings.setValue("recursive", self.recursive.isChecked())
        self.settings.setValue("filters_enabled", self.filter_group.isChecked())
        self.settings.setValue("auto_scan_last_project", self.auto_scan_check.isChecked())

        self.settings.setValue("extensions", self.extensions_edit.text())
        self.settings.setValue("ignored_dirs", self.ignored_edit.text())
        self.settings.setValue("search_text", self.search_edit.text())
        self.settings.setValue("max_size_mb", self.max_size_spin.value())

        unchecked_paths, expanded_paths = self._collect_tree_state()
        self.settings.setValue("unchecked_paths", unchecked_paths)
        self.settings.setValue("expanded_paths", expanded_paths)

        self.settings.sync()

    def closeEvent(self, event):
        self.save_settings()
        super().closeEvent(event)

    # ------------------------ ДЕЙСТВИЯ ------------------------
    def browse_project(self):
        folder = QFileDialog.getExistingDirectory(self, self.t("choose_folder"))
        if folder:
            self.project_path_edit.setText(folder)
            if not self.output_edit.text().strip():
                self.output_edit.setText(self._default_output_path())
            self.scan_project()

    def browse_output(self):
        init = self.output_edit.text().strip()
        if not init:
            init = self._default_output_path()

        f, _ = QFileDialog.getSaveFileName(
            self,
            self.t("save_as"),
            init,
            self.t("file_dialog_filter")
        )
        if f:
            self.output_edit.setText(f)

    def on_language_changed(self, index):
        lang = self.lang_combo.currentData()
        if lang in I18N and lang != self.lang:
            self.lang = lang
            self.retranslate_ui()

    def on_format_changed(self, index):
        if self._loading_settings:
            return

        path = self.output_edit.text().strip()
        if not path:
            self.output_edit.setText(self._default_output_path())
            return

        p = Path(path)
        if not p.suffix or p.suffix.lower() in {".txt", ".md"}:
            new_suffix = ".md" if self.current_format() == "markdown" else ".txt"
            self.output_edit.setText(str(p.with_suffix(new_suffix)))

    def scan_project(self):
        project = self.project_path_edit.text().strip()
        if not project:
            QMessageBox.warning(self, self.t("warning_title"), self.t("warn_choose_folder"))
            return

        if not Path(project).is_dir():
            QMessageBox.warning(self, self.t("warning_title"), self.t("warn_dir_not_exists"))
            return

        if not self.output_edit.text().strip():
            self.output_edit.setText(self._default_output_path())

        self._set_ui_locked(True)
        self.tree_widget.setUpdatesEnabled(False)
        self.tree_widget.clear()
        self.preview_text.clear()
        self.set_status("scan_started_status")
        self.append_log(self.t("scan_started_log"), "INFO")

        worker = ScanWorker(
            project,
            self.extensions_edit.text(),
            self.ignored_edit.text(),
            self.include_hidden.isChecked(),
            self.recursive.isChecked(),
            self.max_size_spin.value(),
            self.lang
        )
        self._track_worker(worker)

        worker.signals.log.connect(self.append_log)
        worker.signals.tree_built.connect(self.build_tree)
        worker.signals.error.connect(self.on_error)

        self.threadpool.start(worker)

    def build_tree(self, files, file_checked, project_path):
        try:
            old_checked = dict(self.file_checked)

            resolved_files = []
            for f in files:
                try:
                    resolved_files.append(Path(f).resolve())
                except Exception:
                    resolved_files.append(Path(f))

            new_checked = {}
            for f in resolved_files:
                f_str = str(f)
                if f in old_checked:
                    checked = old_checked[f]
                elif f_str in self.saved_unchecked_paths:
                    checked = False
                else:
                    checked = file_checked.get(f, True) if isinstance(file_checked, dict) else True
                new_checked[f] = checked

            self.file_checked = new_checked
            self.all_files = resolved_files

            root_path = Path(project_path).resolve()

            with QSignalBlocker(self.tree_widget):
                self.tree_widget.clear()

                root_item = self.tree_widget.add_root(root_path.name or str(root_path), root_path)
                node_map = {root_path: root_item}

                for f in resolved_files:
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
                            rel_folder = str(cur_path.relative_to(root_path))
                            new_item = self.tree_widget.add_folder(cur_item, part, cur_path, rel_folder, checked=True)
                            node_map[cur_path] = new_item
                        cur_item = node_map[cur_path]

                    try:
                        size = f.stat().st_size
                        size_str = format_size(size)
                    except Exception:
                        size_str = "?"

                    ext = f.suffix.lower() or "?"
                    checked = self.file_checked.get(f, True)
                    self.tree_widget.add_file(cur_item, f.name, size_str, ext, f, str(rel), checked)

                self.tree_widget.recalculate_branch_states(root_item)

            self.tree_widget.setEnabled(True)
            root_item.setExpanded(True)
            self._restore_expanded_state()

            self.set_status("scan_done_status", count=len(resolved_files))
            self._set_ui_locked(False)

            self.apply_filter_debounced()

        except Exception as e:
            self.on_error(str(e))
        finally:
            self.tree_widget.setUpdatesEnabled(True)

    def on_search_changed(self, text=""):
        self.search_timer.start(300)

    def apply_filter_debounced(self):
        pattern = self.search_edit.text().strip().lower()
        root = self.tree_widget.topLevelItem(0)
        if not root:
            return

        def show_all(item):
            item.setHidden(False)
            for i in range(item.childCount()):
                show_all(item.child(i))

        if not pattern:
            show_all(root)
            root.setHidden(False)
            return

        def item_text(item):
            name = str(item.data(0, ROLE_BASE_NAME) or "")
            rel = str(item.data(0, ROLE_REL_PATH) or "")
            return f"{name} {rel}".lower()

        def filter_item(item, is_root=False):
            own_match = pattern in item_text(item)
            child_match = False

            for i in range(item.childCount()):
                if filter_item(item.child(i), False):
                    child_match = True

            visible = is_root or own_match or child_match
            item.setHidden(False if is_root else not visible)
            return visible

        filter_item(root, True)

    def on_tree_current_item_changed(self, current, previous):
        if current and current.childCount() == 0:
            file_path_str = current.data(0, ROLE_PATH)
            if file_path_str:
                self.show_preview(Path(file_path_str))
        else:
            self.preview_text.clear()

    def show_preview(self, path):
        if not Path(path).exists():
            self.preview_text.setPlainText(self.t("file_not_found"))
            return

        try:
            size = path.stat().st_size
        except Exception:
            size = None

        if size is not None and size > MAX_PREVIEW_BYTES:
            self.preview_text.setPlainText(
                f"{self.t('preview_too_large')}\n"
                f"{path}\n"
                f"{self.t('size_label')}: {format_size(size)}"
            )
            return

        content = ExportFormatter.read_preview(path, self.lang, MAX_PREVIEW_BYTES)
        self.preview_text.setPlainText(content)

    def on_file_selection_changed(self, file_path_str, checked):
        self.file_checked[Path(file_path_str).resolve()] = checked

    def _set_recursive_check(self, item, checked):
        self.tree_widget.set_subtree_checked(item, checked)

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
                if item.checkState(0) == Qt.CheckState.Checked:
                    f_str = item.data(0, ROLE_PATH)
                    if f_str:
                        selected.append(Path(f_str).resolve())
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
            p = p.with_suffix(".md" if self.current_format() == "markdown" else ".txt")
        return str(p)

    def _set_ui_locked(self, locked: bool):
        widgets = [
            self.project_path_edit,
            self.browse_btn,
            self.scan_btn,
            self.tree_widget,
            self.extensions_edit,
            self.ignored_edit,
            self.include_hidden,
            self.recursive,
            self.max_size_spin,
            self.search_edit,
            self.filter_group,
            self.output_edit,
            self.format_combo,
            self.include_tree_check,
            self.copy_to_clipboard_check,
            self.copy_only_btn,
            self.export_btn,
            self.auto_scan_check,
            self.lang_combo,
        ]
        for w in widgets:
            w.setEnabled(not locked)

    def export_project(self):
        selected = self._get_selected_files()
        if not selected:
            QMessageBox.warning(self, self.t("warning_title"), self.t("warn_no_file_selected"))
            return

        out = self._ensure_output_path(self.output_edit.text())
        if not out:
            out = self._default_output_path()
            self.output_edit.setText(out)

        if not out:
            QMessageBox.warning(self, self.t("warning_title"), self.t("warn_set_output"))
            return

        if not self._confirm_large_operation(selected, self.t("op_export")):
            return

        self._set_ui_locked(True)
        self.set_status("export_status")

        worker = ExportWorker(
            selected,
            self.project_path_edit.text().strip(),
            out,
            self.current_format(),
            self.include_tree_check.isChecked(),
            self.copy_to_clipboard_check.isChecked(),
            self.lang
        )
        self._track_worker(worker)

        worker.signals.log.connect(self.append_log)
        worker.signals.progress.connect(
            lambda cur, total: self.progress_bar.setValue(int(cur / total * 100)) if total else None
        )
        worker.signals.error.connect(self.on_error)
        worker.signals.clipboard_ready.connect(lambda txt: QGuiApplication.clipboard().setText(txt))
        worker.signals.finished.connect(lambda: self.export_finished(out))

        self.threadpool.start(worker)

    def copy_only(self):
        selected = self._get_selected_files()
        if not selected:
            QMessageBox.warning(self, self.t("warning_title"), self.t("warn_no_file_selected"))
            return

        if not self._confirm_large_operation(selected, self.t("op_copy")):
            return

        self._set_ui_locked(True)
        self.set_status("copy_status")

        worker = CopyOnlyWorker(
            selected,
            self.project_path_edit.text().strip(),
            self.current_format(),
            self.include_tree_check.isChecked(),
            self.lang
        )
        self._track_worker(worker)

        worker.signals.log.connect(self.append_log)
        worker.signals.error.connect(self.on_error)
        worker.signals.progress.connect(
            lambda cur, total: self.progress_bar.setValue(int(cur / total * 100)) if total else None
        )
        worker.signals.clipboard_ready.connect(lambda txt: QGuiApplication.clipboard().setText(txt))
        worker.signals.finished.connect(self.copy_finished)

        self.threadpool.start(worker)

    def copy_finished(self):
        self.set_status("copy_finished_status")
        self._set_ui_locked(False)
        QMessageBox.information(self, self.t("success_title"), self.t("copy_success"))

    def export_finished(self, path):
        self.set_status("export_finished_status")
        self._set_ui_locked(False)
        QMessageBox.information(self, self.t("success_title"), self.t("export_success", path=path))

    def append_log(self, msg, level="INFO"):
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.appendPlainText(f"[{timestamp}] {level}: {msg}")

    def on_error(self, err_msg):
        self.tree_widget.setUpdatesEnabled(True)
        self.tree_widget.setEnabled(True)
        self.set_status("error_status")
        self._set_ui_locked(False)
        QMessageBox.critical(self, self.t("error_title"), err_msg)


def main():
    app = QApplication(sys.argv)
    app.setOrganizationName(APP_ORG)
    app.setApplicationName(APP_NAME)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
