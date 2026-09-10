"""Return text from the .txt corpus, random start. Dumb producer"""

import random

FILE_PATH = "/home/alanmist/Deliverable/Typing_test/src/pg1661.txt"


def get_passage(target_length):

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
