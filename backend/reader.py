import io

from docx import Document
from docx.table import Table
from pypdf import PdfReader


def read_document(name, data):
    name = name.lower()
    if name.endswith(".pdf"):
        pages = PdfReader(io.BytesIO(data)).pages
        text = "\n".join(page.extract_text() or "" for page in pages)
        return join_wrapped_lines(text)
    if name.endswith(".docx"):
        return read_word(data)
    if name.endswith(".txt"):
        return data.decode("utf-8-sig", errors="replace").strip()
    raise ValueError("Unsupported file type")


def read_word(data):
    lines = []
    for block in Document(io.BytesIO(data)).iter_inner_content():
        if isinstance(block, Table):
            for row in block.rows:
                lines.append("\t".join(cell.text for cell in row.cells))
        else:
            lines.append(block.text)
    return "\n".join(lines).strip()


def join_wrapped_lines(text):
    lines = []
    previous = ""
    for line in text.splitlines():
        line = line.strip()
        if not line:
            previous = ""
            continue
        # A line that stops mid-sentence continues on the next one
        if previous and not previous.endswith((".", "!", "?", ":")) and (
            line[0].islower() or len(previous) > 60
        ):
            lines[-1] = f"{lines[-1]} {line}"
        else:
            lines.append(line)
        previous = line
    return "\n".join(lines)