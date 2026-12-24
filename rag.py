"""Document search (RAG): load the university documents, split them into
sections, and find the sections that best match a question with BM25."""

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "to", "of", "in", "on",
    "for", "and", "or", "it", "its", "this", "that", "with", "as", "by", "at",
    "what", "how", "why", "when", "which", "who", "do", "does", "can", "i",
    "you", "me", "my", "about", "from", "should", "there", "if", "will", "get",
    "university", "demo", "fictional",
}


@dataclass
class Section:
    source: str  # file name, e.g. exam_regulations.md
    title: str   # section heading, e.g. Grade Appeals
    text: str


def stem(word):
    """Tiny stemmer: 'registering', 'registered' and 'registers' become 'register'."""
    for suffix in ("ing", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [stem(w) for w in words if w not in STOPWORDS]


def load_sections(folder="docs"):
    """Split every .md file into one section per '## ' heading."""
    sections = []
    for path in sorted(Path(folder).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for part in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
            title, _, body = part.partition("\n")
            sections.append(Section(path.name, title.strip(), body.strip()))
    return sections


class Retriever:
    """BM25 ranking: a word counts more when it is rare across all sections
    and appears often in this section. The title is counted twice."""

    def __init__(self, sections, k1=1.5, b=0.75):
        self.sections = sections
        self.k1 = k1
        self.b = b
        self.tokens = [tokenize(f"{s.title} {s.title} {s.text}") for s in sections]
        self.counts = [Counter(t) for t in self.tokens]
        self.avg_len = sum(len(t) for t in self.tokens) / len(self.tokens)
        n = len(sections)
        doc_freq = Counter(word for t in self.tokens for word in set(t))
        self.idf = {w: math.log(1 + (n - df + 0.5) / (df + 0.5)) for w, df in doc_freq.items()}

    def search(self, query, k=3):
        """Return up to k (score, section) pairs, best first. Empty if no word matches."""
        terms = tokenize(query)
        results = []
        for section, counts, tokens in zip(self.sections, self.counts, self.tokens):
            score = 0.0
            for term in terms:
                freq = counts.get(term, 0)
                if freq:
                    norm = 1 - self.b + self.b * len(tokens) / self.avg_len
                    score += self.idf[term] * freq * (self.k1 + 1) / (freq + self.k1 * norm)
            if score > 0:
                results.append((score, section))
        results.sort(key=lambda pair: pair[0], reverse=True)
        return results[:k]
