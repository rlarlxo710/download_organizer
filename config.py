from pathlib import Path

DOWNLOADS_DIR = Path.home() / "Downloads"
ARCHIVE_DIR_NAME = "Archive"
ARCHIVE_THRESHOLD_DAYS = 90

CATEGORY_MAP: dict[str, set[str]] = {
    "Images": {
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp",
        ".ico", ".tiff", ".tif", ".raw", ".heic", ".heif", ".psd", ".ai",
    },
    "Documents": {
        ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
        ".txt", ".csv", ".odt", ".ods", ".odp", ".hwp", ".hwpx",
        ".rtf", ".md", ".epub", ".pages", ".numbers", ".key",
    },
    "Videos": {
        ".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm",
        ".m4v", ".mpeg", ".mpg", ".3gp", ".ts", ".vob",
    },
    "Audio": {
        ".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a",
        ".opus", ".aiff", ".alac",
    },
    "Archives": {
        ".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz",
        ".z", ".lzma",
    },
    "Executables": {
        ".exe", ".msi", ".bat", ".cmd", ".ps1", ".vbs",
    },
    "Code": {
        ".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c",
        ".h", ".go", ".rs", ".php", ".rb", ".swift", ".kt", ".cs",
        ".json", ".xml", ".yaml", ".yml", ".toml", ".sql", ".sh",
    },
}

# Catch-all category name
OTHERS_CATEGORY = "Others"

# All managed category directory names (excludes Archive)
CATEGORY_NAMES = list(CATEGORY_MAP.keys()) + [OTHERS_CATEGORY]

# Extensions to ignore while a file is still being downloaded/written
TEMP_EXTENSIONS = {".crdownload", ".part", ".tmp", ".download", ".incomplete"}

CATEGORY_ICONS = {
    "Images":      "🖼 ",
    "Documents":   "📄",
    "Videos":      "🎬",
    "Audio":       "🎵",
    "Archives":    "📦",
    "Executables": "⚙ ",
    "Code":        "💻",
    "Others":      "📁",
    "Archive":     "🗄 ",
}
