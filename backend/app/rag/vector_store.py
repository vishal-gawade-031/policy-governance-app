import os
import json
import re
import pickle
import logging
import numpy as np
from typing import List, Dict, Any, Optional
logger = logging.getLogger(__name__)

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except (ImportError, Exception) as err:
    logger.warning(f"sklearn not available ({err}); using pure-Python vectorizer fallback.")
    SKLEARN_AVAILABLE = False
    TfidfVectorizer = None
    cosine_similarity = None

import math

class SimpleTfidfVectorizer:
    def __init__(self, stop_words="english", max_features=30000):
        self.max_features = max_features
        self.stop_words = {
            "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", "aren't",
            "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but", "by",
            "can't", "cannot", "could", "couldn't", "did", "didn't", "do", "does", "doesn't", "doing", "don't",
            "down", "during", "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't", "have",
            "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here", "here's", "hers", "herself",
            "him", "himself", "his", "how", "how's", "i", "i'd", "i'll", "i'm", "i've", "if", "in", "into",
            "is", "isn't", "it", "it's", "its", "itself", "let's", "me", "more", "most", "mustn't", "my",
            "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought", "our",
            "ours", "ourselves", "out", "over", "own", "same", "shan't", "she", "she'd", "she'll", "she's",
            "should", "shouldn't", "so", "some", "such", "than", "that", "that's", "the", "their", "theirs",
            "them", "themselves", "then", "there", "there's", "these", "they", "they'd", "they'll", "they're",
            "they've", "this", "those", "through", "to", "too", "under", "until", "up", "very", "was", "wasn't",
            "we", "we'd", "we'll", "we're", "we've", "were", "weren't", "what", "what's", "when", "when's",
            "where", "where's", "which", "while", "who", "who's", "whom", "why", "why's", "with", "won't",
            "would", "wouldn't", "you", "you'd", "you'll", "you're", "you've", "your", "yours", "yourself", "yourselves"
        }
        self.vocab = {}
        self.idf = {}
        self.doc_vectors = []

    def _tokenize(self, text: str):
        words = re.findall(r'\b[a-zA-Z0-9_\-]+\b', text.lower())
        tokens = []
        for i, w in enumerate(words):
            if w not in self.stop_words and len(w) > 1:
                tokens.append(w)
            if i < len(words) - 1:
                tokens.append(f"{w}_{words[i+1]}")
        return tokens

    def fit_transform(self, corpus: List[str]):
        doc_tokens = [self._tokenize(doc) for doc in corpus]
        df = {}
        for tokens in doc_tokens:
            for term in set(tokens):
                df[term] = df.get(term, 0) + 1

        sorted_terms = sorted(df.keys(), key=lambda t: df[t], reverse=True)[:self.max_features]
        self.vocab = {term: idx for idx, term in enumerate(sorted_terms)}

        n_docs = len(corpus)
        self.idf = {
            term: math.log((1 + n_docs) / (1 + df[term])) + 1.0
            for term in self.vocab
        }

        self.doc_vectors = [self._vectorize(tokens) for tokens in doc_tokens]
        return np.array(self.doc_vectors, dtype=np.float32)

    def _vectorize(self, tokens: List[str]):
        counts = {}
        for t in tokens:
            if t in self.vocab:
                counts[t] = counts.get(t, 0) + 1
        vec = np.zeros(len(self.vocab), dtype=np.float32)
        for t, count in counts.items():
            idx = self.vocab[t]
            tf = 1.0 + math.log(count)
            vec[idx] = tf * self.idf[t]
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec /= norm
        return vec

    def transform(self, texts: List[str]):
        return np.array([self._vectorize(self._tokenize(t)) for t in texts], dtype=np.float32)

SYNONYM_REPLACEMENTS = [
    (r'\bagm\b', 'annual general meeting annual general body meeting'),
    (r'\bpacs\b', 'primary agricultural credit society cooperative'),
    (r'\bkcc\b', 'kisan credit card crop loan agricultural credit'),
    (r'\brtc\b', 'record of rights tenancy crop land holding pahani'),
    (r'\bpahani\b', 'rtc land record agricultural produce'),
    (r'\bfpo\b', 'farmer producer organization'),
    (r'\bkcs\b', 'karnataka co-operative societies'),
]

class HybridVectorStore:
    def __init__(self, storage_dir: str = "knowledge_base/embeddings"):
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)
        self.vectorizer_path = os.path.join(self.storage_dir, "tfidf_vectorizer.pkl")
        self.matrix_path = os.path.join(self.storage_dir, "chunk_matrix.pkl")
        self.chunks_path = os.path.join(self.storage_dir, "chunks_metadata.json")

        self.vectorizer = None
        self.chunk_matrix = None
        self.chunks: List[Dict[str, Any]] = []

        self.load_if_exists()

    def build_index(self, chunks: List[Dict[str, Any]]):
        if not chunks:
            logger.warning("No chunks provided to build vector index.")
            return

        self.chunks = chunks
        corpus = [
            f"{c.get('document_name', '')} {c.get('section_or_rule', '')} {c.get('topic', '')} {c.get('text', '')}"
            for c in chunks
        ]

        if SKLEARN_AVAILABLE:
            self.vectorizer = TfidfVectorizer(
                ngram_range=(1, 2),
                sublinear_tf=True,
                stop_words="english",
                max_features=30000
            )
        else:
            self.vectorizer = SimpleTfidfVectorizer(
                stop_words="english",
                max_features=30000
            )
        self.chunk_matrix = self.vectorizer.fit_transform(corpus)

        # Save to disk
        try:
            with open(self.vectorizer_path, "wb") as f:
                pickle.dump(self.vectorizer, f)
            with open(self.matrix_path, "wb") as f:
                pickle.dump(self.chunk_matrix, f)
        except Exception as e:
            logger.warning(f"Could not pickle vectorizer/matrix: {e}")

        with open(self.chunks_path, "w", encoding="utf-8") as f:
            json.dump(self.chunks, f, indent=2, ensure_ascii=False)

        logger.info(f"Built and persisted vector index for {len(chunks)} chunks.")

    def load_if_exists(self) -> bool:
        if (os.path.exists(self.vectorizer_path) and 
            os.path.exists(self.matrix_path) and 
            os.path.exists(self.chunks_path)):
            try:
                with open(self.vectorizer_path, "rb") as f:
                    self.vectorizer = pickle.load(f)
                with open(self.matrix_path, "rb") as f:
                    self.chunk_matrix = pickle.load(f)
                with open(self.chunks_path, "r", encoding="utf-8") as f:
                    self.chunks = json.load(f)
                logger.info(f"Loaded existing vector index with {len(self.chunks)} chunks.")
                return True
            except Exception as e:
                logger.warning(f"Pickle load failed ({e}), rebuilding index from chunks metadata...")

        if os.path.exists(self.chunks_path):
            try:
                with open(self.chunks_path, "r", encoding="utf-8") as f:
                    self.chunks = json.load(f)
                self.build_index(self.chunks)
                return True
            except Exception as e:
                logger.error(f"Error rebuilding index: {e}")
                return False
        return False

    def search(self, query: str, top_k: int = 5, threshold: float = 0.05) -> List[Dict[str, Any]]:
        if not self.vectorizer or self.chunk_matrix is None or not self.chunks:
            return []

        clean_q = query.strip()
        if not clean_q:
            return []

        # Synonym / acronym expansion
        expanded_q = clean_q
        for pat, repl in SYNONYM_REPLACEMENTS:
            expanded_q = re.sub(pat, repl, expanded_q, flags=re.IGNORECASE)

        # Transform query
        q_vec = self.vectorizer.transform([expanded_q])
        if SKLEARN_AVAILABLE and cosine_similarity is not None:
            raw_sims = cosine_similarity(q_vec, self.chunk_matrix).flatten()
        else:
            raw_sims = np.dot(self.chunk_matrix, q_vec[0]).flatten()

        # Stopword filtering for keywords
        stopwords = {"what", "which", "where", "when", "how", "who", "whom", "this", "that", "there", "these", "those", "does", "doesnt", "from", "with", "about", "under", "have", "been", "the", "are", "can", "for", "and", "tell"}
        raw_kws = [w.lower() for w in re.findall(r'\b[a-zA-Z0-9_\-]+\b', expanded_q) if len(w) > 2]
        keywords = [w for w in raw_kws if w not in stopwords]

        # Extract explicit section mentions (e.g. section 70, section 63, section 16, section 29C, section 29-C, etc.)
        sec_match = re.search(r'(?:section|sec|rule)\s*(\d+)\s*[-]?\s*([a-zA-Z]?)', clean_q, re.IGNORECASE)
        target_sec_num = sec_match.group(1).lower() if sec_match else None
        target_sec_suffix = sec_match.group(2).lower() if sec_match else ""

        results = []
        for idx, base_score in enumerate(raw_sims):
            chunk = self.chunks[idx]
            final_score = float(base_score)

            chunk_sec = str(chunk.get("section_or_rule", "")).lower()
            chunk_doc = str(chunk.get("document_name", "")).lower()
            chunk_topic = str(chunk.get("topic", "")).lower()
            c_text_lower = (chunk.get("text", "") + " " + chunk_sec + " " + chunk_topic).lower()

            # Boost if section number directly matches
            if target_sec_num:
                if target_sec_suffix:
                    pattern = r'\b(?:section|rule|sec)\s*' + re.escape(target_sec_num) + r'\s*[-]?\s*' + re.escape(target_sec_suffix) + r'\b'
                else:
                    pattern = r'\b(?:section|rule|sec)\s*' + re.escape(target_sec_num) + r'\b'
                if re.search(pattern, chunk_sec) or re.search(pattern, c_text_lower):
                    final_score += 0.40

            # Document preference boost if named in query
            if "souharda" in clean_q.lower() and "souharda" in chunk_doc:
                final_score += 0.20
            elif "rules" in clean_q.lower() and "rules" in chunk_doc:
                final_score += 0.15
            elif "1959" in clean_q or ("act" in clean_q.lower() and "1959" in chunk_doc):
                final_score += 0.10

            # Keyword matching
            if keywords:
                matched_kws = sum(1 for kw in keywords if kw in c_text_lower)
                if matched_kws > 0:
                    final_score += (matched_kws / len(keywords)) * 0.35

            if final_score >= threshold:
                chunk_copy = dict(chunk)
                chunk_copy["score"] = round(min(final_score, 1.0), 3)
                results.append(chunk_copy)

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]
