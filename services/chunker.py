import re
from typing import List
import logging

logger = logging.getLogger(__name__)


def chunk_text(text: str, max_words: int = 500) -> List[str]:
    if not text or not text.strip():
        logger.warning("Empty text provided for chunking")
        return []

    text = text.strip()
    words = text.split()

    if len(words) <= max_words:
        logger.info(f"Text has {len(words)} words, no chunking needed")
        return [text]

    chunks = []
    current_chunk = []
    current_word_count = 0

    sentences = re.split(r'([.!?]+\s+)', text)

    for i in range(0, len(sentences), 2):
        sentence = sentences[i]
        separator = sentences[i + 1] if i + 1 < len(sentences) else ''
        sentence_full = sentence + separator

        sentence_words = sentence.split()
        sentence_word_count = len(sentence_words)

        if current_word_count + sentence_word_count <= max_words:
            current_chunk.append(sentence_full)
            current_word_count += sentence_word_count
        else:
            if current_chunk:
                chunks.append(''.join(current_chunk).strip())

            if sentence_word_count > max_words:
                sub_words = sentence_words
                while sub_words:
                    chunk_words = sub_words[:max_words]
                    chunks.append(' '.join(chunk_words))
                    sub_words = sub_words[max_words:]
                current_chunk = [separator] if separator else []
                current_word_count = 0
            else:
                current_chunk = [sentence_full]
                current_word_count = sentence_word_count

    if current_chunk:
        chunks.append(''.join(current_chunk).strip())

    logger.info(f"Split text into {len(chunks)} chunks from {len(words)} total words")
    return chunks


def save_chunks(chunks: List[str], chunks_dir: str) -> List[str]:
    chunk_files = []

    for idx, chunk in enumerate(chunks, 1):
        chunk_file = f"{chunks_dir}/chunk_{idx}.txt"
        with open(chunk_file, 'w', encoding='utf-8') as f:
            f.write(chunk)
        chunk_files.append(chunk_file)
        logger.info(f"Saved chunk {idx} to {chunk_file}")

    return chunk_files
