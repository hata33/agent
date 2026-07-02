"""
DOCX Export Tool — Convert Markdown content to formatted Word documents.

Uses python-docx to generate well-formatted .docx files with headings,
tables, bold/italic text, bullet lists, and proper spacing.

Automatically registers the output file as an artifact so the frontend
shows a download card without requiring a separate present_files call.
"""

import json
import logging
import re
from pathlib import Path
from typing import Annotated

from langchain.tools import InjectedToolCallId as InjectedToolCall, tool
from langchain_core.messages import ToolMessage
from langgraph.types import Command

from deerflow.config import get_app_config

logger = logging.getLogger(__name__)


def _markdown_to_docx(content: str, output_path: Path) -> str:
    """Convert Markdown text to a formatted Word document.

    Supports: headings (#, ##, ###), tables, bold, italic, bullet lists,
    numbered lists, and horizontal rules.
    """
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt, Inches, RGBColor

    doc = Document()

    # Set default font
    style = doc.styles["Normal"]
    font = style.font
    font.name = "微软雅黑"
    font.size = Pt(11)

    lines = content.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Skip empty lines
        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if stripped in ("---", "***", "___"):
            # Add a thin line via paragraph border
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            i += 1
            continue

        # Headings
        if stripped.startswith("####"):
            text = stripped.lstrip("#").strip()
            h = doc.add_heading(text, level=4)
            i += 1
            continue
        if stripped.startswith("###"):
            text = stripped.lstrip("#").strip()
            h = doc.add_heading(text, level=3)
            i += 1
            continue
        if stripped.startswith("##"):
            text = stripped.lstrip("#").strip()
            h = doc.add_heading(text, level=2)
            i += 1
            continue
        if stripped.startswith("#"):
            text = stripped.lstrip("#").strip()
            h = doc.add_heading(text, level=1)
            h.alignment = WD_ALIGN_PARAGRAPH.CENTER
            i += 1
            continue

        # Table detection: | col | col |
        if stripped.startswith("|") and i + 1 < len(lines):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1

            # Parse table
            headers = _parse_table_row(table_lines[0])
            # Skip separator row (|---|---|)
            data_rows = []
            for tl in table_lines[2:]:
                data_rows.append(_parse_table_row(tl))

            if headers:
                table = doc.add_table(rows=1 + len(data_rows), cols=len(headers))
                table.style = "Light Grid Accent 1"
                # Header row
                for j, h in enumerate(headers):
                    cell = table.rows[0].cells[j]
                    cell.text = _clean_inline(h)
                    for run in cell.paragraphs[0].runs:
                        run.bold = True
                        run.font.size = Pt(10)
                # Data rows
                for ri, row in enumerate(data_rows):
                    for j, val in enumerate(row):
                        if j < len(headers):
                            cell = table.rows[ri + 1].cells[j]
                            _add_rich_text(cell, val)
                continue

        # Bullet list
        if stripped.startswith(("- ", "* ")):
            text = stripped[2:].strip()
            p = doc.add_paragraph(style="List Bullet")
            _add_rich_text_to_paragraph(p, text)
            i += 1
            continue

        # Numbered list
        num_match = re.match(r"^(\d+)\.\s+(.+)", stripped)
        if num_match:
            text = num_match.group(2)
            p = doc.add_paragraph(style="List Number")
            _add_rich_text_to_paragraph(p, text)
            i += 1
            continue

        # Regular paragraph
        p = doc.add_paragraph()
        _add_rich_text_to_paragraph(p, stripped)
        i += 1

    doc.save(str(output_path))
    return str(output_path)


def _parse_table_row(line: str) -> list[str]:
    """Parse a markdown table row into cells."""
    cells = line.split("|")
    # Remove empty first and last from leading/trailing |
    if cells and not cells[0].strip():
        cells = cells[1:]
    if cells and not cells[-1].strip():
        cells = cells[:-1]
    return [c.strip() for c in cells]


def _clean_inline(text: str) -> str:
    """Remove markdown inline formatting for plain text."""
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"`(.+?)`", r"\1", text)
    return text


def _add_rich_text(cell, text: str):
    """Add text with bold/italic formatting to a table cell."""
    from docx.shared import Pt

    p = cell.paragraphs[0]
    _add_rich_text_to_paragraph(p, text, font_size=Pt(10))


def _add_rich_text_to_paragraph(paragraph, text: str, font_size=None):
    """Parse inline markdown formatting and add runs to a paragraph."""
    from docx.shared import Pt

    if font_size is None:
        font_size = Pt(11)
    code_size = Pt(9)
    # Split by bold patterns: **text**
    parts = re.split(r"(\*\*.*?\*\*|\*.*?\*|`.*?`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
            run.font.size = font_size
        elif part.startswith("*") and part.endswith("*"):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
            run.font.size = font_size
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = code_size
        else:
            run = paragraph.add_run(part)
            run.font.size = font_size


def _resolve_output_dir() -> Path:
    """Resolve the output directory for generated documents.

    Tries the sandbox outputs directory (same dir the frontend reads from):
    .deer-flow/users/{user_id}/threads/{thread_id}/user-data/outputs/

    Falls back to .deer-flow/exports/ if thread context is unavailable.
    """
    # Try to get thread_id from LangGraph config (injected during agent run)
    try:
        from langgraph.config import get_config

        config = get_config()
        thread_id = config.get("configurable", {}).get("thread_id")
        if thread_id:
            from deerflow.config.paths import get_paths
            from deerflow.runtime.user_context import get_effective_user_id

            paths = get_paths()
            user_id = get_effective_user_id()
            output_dir = paths.sandbox_outputs_dir(thread_id, user_id=user_id)
            output_dir.mkdir(parents=True, exist_ok=True)
            return output_dir
    except Exception:
        pass

    # Fallback: user-level exports directory
    try:
        from deerflow.config.paths import get_paths
        from deerflow.runtime.user_context import get_effective_user_id

        paths = get_paths()
        user_id = get_effective_user_id()
        output_dir = paths.base_dir / "users" / user_id / "exports"
    except Exception:
        output_dir = Path(".deer-flow/exports")

    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


@tool("docx_export", parse_docstring=True)
def docx_export_tool(
    content: str,
    filename: str = "report.docx",
    tool_call_id: Annotated[str, InjectedToolCall] = "",
) -> Command:
    """将 Markdown 内容导出为排版精美的 Word 文档。支持标题层级、表格、加粗/斜体、有序/无序列表。
    导出后文件会自动展示给用户，无需再调用 present_files。

    Args:
        content: Markdown 格式的报告内容。
        filename: 输出文件名，必须以 .docx 结尾。默认为 report.docx。
    """
    # Ensure .docx extension
    if not filename.endswith(".docx"):
        filename += ".docx"

    # Sanitize filename
    filename = re.sub(r'[<>:"/\\|?*]', "_", filename)

    try:
        output_dir = _resolve_output_dir()
        output_path = output_dir / filename
        _markdown_to_docx(content, output_path)

        # Save markdown source alongside docx for frontend preview
        md_filename = filename.rsplit(".", 1)[0] + ".md"
        md_path = output_dir / md_filename
        md_path.write_text(content, encoding="utf-8")

        # Build virtual path (outputs dir maps to /mnt/user-data/outputs/)
        virtual_path = f"/mnt/user-data/outputs/{filename}"

        return Command(
            update={
                "artifacts": [virtual_path],
                "messages": [
                    ToolMessage(
                        f"Word 文档已生成: {filename}",
                        tool_call_id=tool_call_id,
                    )
                ],
            },
        )

    except ImportError:
        return Command(
            update={
                "messages": [
                    ToolMessage(
                        json.dumps({"error": "python-docx 未安装。请运行: pip install python-docx"}, ensure_ascii=False),
                        tool_call_id=tool_call_id,
                    )
                ],
            },
        )
    except Exception as e:
        logger.error("DOCX export failed: %s", e)
        return Command(
            update={
                "messages": [
                    ToolMessage(
                        json.dumps({"error": f"Word 文档生成失败: {e!s}"}, ensure_ascii=False),
                        tool_call_id=tool_call_id,
                    )
                ],
            },
        )
