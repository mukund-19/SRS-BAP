from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import logging

logger = logging.getLogger(__name__)


def parse_field_block(lines: list, start_idx: int) -> tuple:
    field_data = {
        "field_number": "",
        "name": "",
        "type": "",
        "mandatory": "",
        "grid": "",
        "validation": "",
        "default": "",
        "readonly": "",
        "source": "",
        "options": [],
        "condition": "",
        "help_text": ""
    }

    i = start_idx
    field_line = lines[i].strip()

    if field_line.startswith("FIELD|"):
        field_data["field_number"] = field_line.replace("FIELD|", "").strip()

    i += 1
    while i < len(lines):
        line = lines[i].strip()

        if line.startswith("FIELD|") or line.startswith("PAGE|") or line.startswith("SECTION|") or line.startswith("APPENDIX|"):
            break

        if line.startswith("NAME|"):
            field_data["name"] = line.replace("NAME|", "").strip()
        elif line.startswith("TYPE|"):
            field_data["type"] = line.replace("TYPE|", "").strip()
        elif line.startswith("MANDATORY|"):
            field_data["mandatory"] = line.replace("MANDATORY|", "").strip()
        elif line.startswith("GRID|"):
            field_data["grid"] = line.replace("GRID|", "").strip()
        elif line.startswith("MAX_LENGTH|"):
            max_len = line.replace("MAX_LENGTH|", "").strip()
            if max_len and field_data["validation"]:
                field_data["validation"] += f"; Max length: {max_len}"
            elif max_len:
                field_data["validation"] = f"Max length: {max_len}"
        elif line.startswith("PATTERN|"):
            pattern = line.replace("PATTERN|", "").strip()
            if pattern and field_data["validation"]:
                field_data["validation"] += f"; Pattern: {pattern}"
            elif pattern:
                field_data["validation"] = f"Pattern: {pattern}"
        elif line.startswith("VALIDATION|"):
            validation = line.replace("VALIDATION|", "").strip()
            if validation:
                if field_data["validation"]:
                    field_data["validation"] += f"; {validation}"
                else:
                    field_data["validation"] = validation
        elif line.startswith("DEFAULT|"):
            field_data["default"] = line.replace("DEFAULT|", "").strip()
        elif line.startswith("READONLY|"):
            field_data["readonly"] = line.replace("READONLY|", "").strip()
        elif line.startswith("SOURCE|"):
            field_data["source"] = line.replace("SOURCE|", "").strip()
        elif line.startswith("OPTIONS|"):
            option = line.replace("OPTIONS|", "").strip()
            if option:
                field_data["options"].append(option)
        elif line.startswith("CONDITION|"):
            field_data["condition"] = line.replace("CONDITION|", "").strip()
        elif line.startswith("HELP_TEXT|"):
            field_data["help_text"] = line.replace("HELP_TEXT|", "").strip()

        i += 1

    return field_data, i


def generate_docx(merged_text: str, output_path: str) -> None:
    doc = Document()

    title = doc.add_heading('Software Requirements Specification (SRS)', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph('Generated from FRS document using automated transformation pipeline')
    doc.add_paragraph()

    table = doc.add_table(rows=1, cols=12)
    table.style = 'Light Grid Accent 1'

    header_cells = table.rows[0].cells
    headers = [
        "Field Number",
        "Name",
        "Type",
        "Mandatory",
        "Grid",
        "Validation",
        "Default",
        "Readonly",
        "Source",
        "Options",
        "Condition",
        "Help Text"
    ]

    for idx, header in enumerate(headers):
        cell = header_cells[idx]
        cell.text = header
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.bold = True
                run.font.size = Pt(10)

    lines = merged_text.split('\n')
    i = 0
    fields_added = 0

    while i < len(lines):
        line = lines[i].strip()

        if line.startswith("FIELD|"):
            field_data, next_i = parse_field_block(lines, i)

            row_cells = table.add_row().cells

            row_cells[0].text = field_data["field_number"]
            row_cells[1].text = field_data["name"]
            row_cells[2].text = field_data["type"]
            row_cells[3].text = field_data["mandatory"]
            row_cells[4].text = field_data["grid"]
            row_cells[5].text = field_data["validation"]
            row_cells[6].text = field_data["default"]
            row_cells[7].text = field_data["readonly"]
            row_cells[8].text = field_data["source"]
            row_cells[9].text = '\n'.join(field_data["options"])
            row_cells[10].text = field_data["condition"]
            row_cells[11].text = field_data["help_text"]

            for cell in row_cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.size = Pt(9)

            fields_added += 1
            i = next_i
        else:
            i += 1

    logger.info(f"Generated DOCX with {fields_added} fields")

    appendix_lines = [line for line in lines if line.startswith("APPENDIX|")]
    if appendix_lines:
        doc.add_page_break()
        doc.add_heading('Appendices', 1)
        for appendix_line in appendix_lines:
            doc.add_paragraph(appendix_line, style='List Bullet')

    doc.save(output_path)
    logger.info(f"DOCX saved to {output_path}")
