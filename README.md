Project Code Exporter

✨ Современный инструмент на PyQt6 для экспорта структуры проекта и исходного кода в единый текстовый или Markdown-файл, подготовленный для анализа ИИ (ChatGPT, Claude, Gemini, Copilot и других LLM).

## Возможности

- Сканирование папки проекта
- Рекурсивный поиск файлов
- Поддержка десятков языков программирования
- Автоматическое определение языка для Markdown code blocks
- Выбор файлов через дерево проекта
- Массовое выделение и снятие выделения
- Поиск файлов по имени
- Игнорирование служебных директорий
- Настраиваемый список расширений
- Предпросмотр содержимого файлов
- Экспорт в:
  - Plain Text
  - Markdown
- Генерация дерева проекта
- Копирование результата в буфер обмена
- Drag & Drop загрузка проектов
- Поддержка больших кодовых баз

## Поддерживаемые языки

Автоматически распознаются:

- Python
- JavaScript
- TypeScript
- HTML
- CSS
- SCSS
- Java
- C
- C++
- C#
- Go
- Rust
- PHP
- Kotlin
- Swift
- Ruby
- Lua
- SQL
- Assembly
- Verilog
- VHDL
- Pascal
- Fortran
- Ada
- Markdown
- YAML
- JSON
- XML
- TOML
- INI

и многие другие.

## Скриншот

Добавьте сюда скриншот интерфейса:

```text
docs/screenshot.png
```

## Установка

### Клонирование

```bash
git clone https://github.com/USERNAME/project-code-exporter.git
cd project-code-exporter
```

### Установка зависимостей

```bash
pip install PyQt6
```

или

```bash
pip install -r requirements.txt
```

## Запуск

```bash
python main.py
```

## Использование

1. Выберите папку проекта или перетащите её в окно.
2. Нажмите «Сканировать».
3. Отметьте нужные файлы.
4. Выберите формат экспорта:
   - plain
   - markdown
5. Укажите путь сохранения.
6. Нажмите «Экспорт».

Либо используйте:

```text
📋 Копировать в буфер (без файла)
```

для моментального получения результата.

## Пример результата

### Структура проекта

```text
src
├── main.py
├── parser.py
└── utils
    └── helpers.py
```

### Экспорт Markdown

````markdown
# src/main.py

```python
print("Hello World")
```
````

## Поддерживаемые специальные файлы

Без расширений:

- Makefile
- Dockerfile
- Jenkinsfile
- README
- LICENSE
- CHANGELOG

Конфигурационные:

- .env
- .gitignore
- .dockerignore
- .editorconfig

## Игнорируемые директории по умолчанию

```text
.git
node_modules
__pycache__
.venv
venv
env
dist
build
.idea
.vscode
```

Список можно изменить в настройках программы.

## Для чего нужен проект

Project Code Exporter позволяет быстро подготовить кодовую базу для:

- ChatGPT
- Claude
- Gemini
- DeepSeek
- Copilot
- Code Review
- Анализа архитектуры
- Рефакторинга
- Генерации документации
- Поиска ошибок

Вместо ручного копирования десятков файлов программа создаёт один структурированный документ.

## Технологии

- Python 3.10+
- PyQt6
- QThreadPool
- QRunnable
- pathlib
- os

## Планы развития

- Подсветка синтаксиса в предпросмотре
- Экспорт в JSON
- Экспорт в ZIP
- Подсчёт токенов через tiktoken
- Профили настроек
- Сохранение проектов
- Автоматическое разделение больших экспортов на части
- Поддержка Git-статуса файлов
- Темы оформления

## Лицензия

MIT License

## Автор

NightFox Developer

Project Code Exporter — инструмент для быстрого экспорта проектов в формат, удобный для анализа современными ИИ-моделями. 🚀
