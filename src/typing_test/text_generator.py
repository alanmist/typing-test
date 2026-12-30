"""Return text from the .txt corpus, random start. Dumb producer"""

import random
import logging
from typing_test import filepath

logger = logging.getLogger(__name__)

FILE_PATH = filepath.BOOK_PATH


def get_passage(target_length: int) -> tuple[str, int, int]:
    try:

        with open(FILE_PATH, "r", encoding="utf-8") as file:
            # start = WORD index (not char). Fragile to re-tokenization — acceptable for v1.
            # v2 (mistakes-per-word, needs DSA): convert to char offset or re-derive.
            corpus = file.read().replace("\n", " ").split()

            # we didn't implement wrap in this version, but in the v2 version wrap will be implemented here
            # caller guarantees target_length <= len(corpus); else randint raises loudly

            start = random.randint(0, len(corpus) - target_length)
            word = corpus[start : start + target_length]
            passage = " ".join(word)

            length = len(word)

        return passage, start, length
    except FileNotFoundError:
        logger.exception("get_passage: didn't find the file")
        raise
