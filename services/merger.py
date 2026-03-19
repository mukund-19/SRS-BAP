import os
from typing import List
import logging

logger = logging.getLogger(__name__)


def merge_outputs(output_files: List[str]) -> str:
    if not output_files:
        logger.warning("No output files to merge")
        return ""

    merged_parts = []
    seen_pages = set()
    seen_sections = set()

    for idx, output_file in enumerate(sorted(output_files), 1):
        if not os.path.exists(output_file):
            logger.warning(f"Output file not found: {output_file}")
            continue

        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()

            if not content:
                logger.warning(f"Empty output file: {output_file}")
                continue

            lines = content.split('\n')
            filtered_lines = []

            for line in lines:
                if line.startswith('PAGE|'):
                    page_key = line.strip()
                    if page_key not in seen_pages:
                        seen_pages.add(page_key)
                        filtered_lines.append(line)
                    else:
                        logger.debug(f"Skipping duplicate PAGE: {page_key}")

                elif line.startswith('SECTION|'):
                    section_key = line.strip()
                    if section_key not in seen_sections:
                        seen_sections.add(section_key)
                        filtered_lines.append(line)
                    else:
                        logger.debug(f"Skipping duplicate SECTION: {section_key}")

                else:
                    filtered_lines.append(line)

            if filtered_lines:
                merged_parts.append('\n'.join(filtered_lines))

            logger.info(f"Merged output file {idx}/{len(output_files)}: {output_file}")

        except Exception as e:
            logger.error(f"Error reading output file {output_file}: {e}")
            continue

    merged_text = '\n\n'.join(merged_parts)
    logger.info(f"Successfully merged {len(output_files)} output files")

    return merged_text
