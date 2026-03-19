import google.generativeai as genai
import asyncio
import logging
from typing import Optional
from .rate_limiter import RateLimiter

logger = logging.getLogger(__name__)

TRANSFORMATION_PROMPT = """You are a document transformation engine for government FormBuilder SRS generation.

TASK:
Convert the provided FRS text into SRS format following the CAF red template. Output must be structured, consistent, and mergeable with outputs from other chunks to generate a final DOCX document in tabular format.

CORE RULES:
- Do NOT invent or omit any field, validation, option, or condition
- Preserve all conditional logic exactly
- Clean and normalize messy input text
- Output plain text only (no markdown, JSON, or code blocks)
- If data missing: write "Not specified in source"
- Use only these field types: text, select, radio, checkbox, date, tel, email, textarea, file, number, multiselect, hidden

STANDARDIZATION:
- Use consistent field naming
- Use snake_case for option values
- Keep same section/page naming
- Do NOT reorder or renumber fields

OUTPUT FORMAT:

PAGE|<page_number>|<page_name>
SECTION|<section_number>|<section_name>
NOTE|<note_text>

FIELD|<field_number>
NAME|<field_name>
TYPE|<field_type>
MANDATORY|Yes/No/Conditional/Auto Populated/Auto Calculated
GRID|6/12
MAX_LENGTH|<value>
PATTERN|<regex>
VALIDATION|<rules>
DEFAULT|<value>
READONLY|Yes/No
SOURCE|MASTER: <table_name>|<field_name> or STATIC or NA

OPTIONS|<option_label>|<snake_case_value>
OPTIONS|<option_label>|<snake_case_value>

CONDITION|<conditional_logic>
HELP_TEXT|<help_text>

SECTION RULES:
RULE|<rule_text>

APPENDIX|A|GLOBAL BUSINESS RULES
APPENDIX|B|APPLICATION STATUS FLOW
APPENDIX|C|DOCUMENT UPLOAD FORMAT
APPENDIX|D|SRS AUTHORING GUIDE

PARSING RULES:
- Merge broken lines
- Normalize types
- Preserve regex/validation
- Extract all options
- Capture conditions exactly
- Mark repeatable sections if present
- Remove duplicates carefully

OUTPUT REQUIREMENTS:
- Do NOT skip any attribute (use NA)
- One field = one block
- No paragraphs, only structured lines
- Must be directly parsable into table rows

FINAL OUTPUT GOAL:
Mergeable structured output for DOCX table generation."""


class GeminiClient:
    def __init__(self, api_key: str, rate_limiter: RateLimiter):
        self.api_key = api_key
        self.rate_limiter = rate_limiter
        self.max_retries = 2

        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel("gemini-3.1-flash-lite-preview")

    async def process_chunk(self, chunk: str, chunk_index: int) -> str:
        await self.rate_limiter.acquire()

        prompt = f"{TRANSFORMATION_PROMPT}\n\n---\n\nFRS TEXT TO CONVERT:\n\n{chunk}"

        for attempt in range(self.max_retries + 1):
            try:
                logger.info(f"Processing chunk {chunk_index} (attempt {attempt + 1})")

                response = await asyncio.to_thread(
                    self.model.generate_content,
                    prompt
                )

                if not response.text:
                    raise ValueError("Empty response from API")

                logger.info(f"Successfully processed chunk {chunk_index}")
                return response.text

            except Exception as e:
                logger.error(f"Error processing chunk {chunk_index} (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries:
                    wait_time = 2 ** attempt
                    logger.info(f"Retrying in {wait_time} seconds...")
                    await asyncio.sleep(wait_time)
                else:
                    raise ValueError(f"Failed to process chunk {chunk_index} after {self.max_retries + 1} attempts: {str(e)}")

        raise ValueError(f"Unexpected error: Failed to process chunk {chunk_index}")
