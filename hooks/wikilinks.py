"""MkDocs hook: перетворює Obsidian [[wikilinks]] на звичайні посилання.

Нерозв'язаний wikilink дає warning, тому mkdocs build --strict падає.
"""
import logging
import posixpath
import re

log = logging.getLogger("mkdocs.hooks.wikilinks")

# Блоки та inline-код пропускаються без змін
TOKEN = re.compile(r"(```.*?```|`[^`\n]*`)|\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", re.S)


def _find(target, files):
    name = f"{target}.md"
    matches = [
        f.src_uri for f in files.documentation_pages()
        if f.src_uri == name or f.src_uri.endswith(f"/{name}")
    ]
    return matches[0] if len(matches) == 1 else None


def on_page_markdown(markdown, page, config, files):
    def replace(match):
        code, target, alias = match.groups()
        if code:
            return code
        found = _find(target.strip(), files)
        if not found:
            log.warning("Зламаний wikilink [[%s]] у %s", target, page.file.src_uri)
            return match.group(0)
        start = posixpath.dirname(page.file.src_uri) or "."
        return f"[{alias or target}]({posixpath.relpath(found, start)})"

    return TOKEN.sub(replace, markdown)
