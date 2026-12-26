"""Duplicate, label-conflict and near-duplicate checks."""

import re

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.feature_extraction.text import TfidfVectorizer

NEAR_DUPLICATE_THRESHOLD = 0.9
_PLACEHOLDER = re.compile(r"\[(?:url|user|email)\]")
_NON_WORD = re.compile(r"[^\w']+|_")


def dedup_key(model_text):
    """Reduce text to its words, so punctuation or links cannot hide a copy."""
    return _NON_WORD.sub(" ", _PLACEHOLDER.sub(" ", model_text)).strip()


def _vectors(keys):
    vectorizer = TfidfVectorizer(token_pattern=r"\S+", dtype=np.float32)
    return vectorizer.fit_transform(keys)


def _similar_pairs(left, right, threshold, chunk=256):
    """Yield (left index, right index) arrays with cosine >= threshold."""
    right_t = right.T.tocsr()
    for start in range(0, left.shape[0], chunk):
        block = (left[start:start + chunk] @ right_t).tocoo()
        keep = block.data >= threshold
        yield block.row[keep] + start, block.col[keep]


def near_duplicate_groups(keys, threshold=NEAR_DUPLICATE_THRESHOLD):
    """Give every text a group id. Near-copies share an id."""
    keys = list(keys)
    matrix = _vectors(keys)
    pairs = list(_similar_pairs(matrix, matrix, threshold))
    rows = np.concatenate([p[0] for p in pairs])
    cols = np.concatenate([p[1] for p in pairs])
    graph = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(keys), len(keys)))
    return connected_components(graph, directed=False)[1]


def near_duplicates_of(keys, reference_keys, threshold=NEAR_DUPLICATE_THRESHOLD):
    """Boolean mask of `keys` that are near-copies of any reference text."""
    keys, reference_keys = list(keys), list(reference_keys)
    mask = np.zeros(len(keys), dtype=bool)
    if not keys or not reference_keys:
        return mask
    matrix = _vectors(keys + reference_keys)
    for rows, _ in _similar_pairs(matrix[:len(keys)], matrix[len(keys):], threshold):
        mask[rows] = True
    return mask


def conflicting_keys(frame):
    """Keys that appear with more than one label."""
    counts = frame.groupby("key")["label"].nunique()
    return set(counts[counts > 1].index)
