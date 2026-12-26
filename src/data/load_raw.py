"""Download (once) and read each raw dataset into `text, label, split` rows.

Raw files stay under data/raw, which Git ignores. `split` is None when the
source has no official split.
"""

import csv
import hashlib
import urllib.error
import urllib.request

import pandas as pd

from src.data.registry import RAW_DIR

_HF = "https://huggingface.co/datasets/{repo}/resolve/{rev}/{path}"
_AFRISENTI = ("masakhane/afrisenti", "eb42667d2e83d0081864767b47681fbaf00144fb")
_AMHARIC_HATE = ("uhhlt/amharichatespeechranlp", "af6f5d115105a75387e8f67843ee77c807b84c4b")
_MENDELEY = "https://data.mendeley.com/public-files/datasets/r2vwjw5rbx/files/{}/file_downloaded"
_MENDELEY_FILES = {
    "Posts.xlsx": (
        "cf83fb50-916f-4db3-8e8e-de3c088ae41a",
        "f596e8775126a7c05110e3151ba70c35c6cda68c2b76666383a428927ce6e55b",
    ),
    "Labels.xlsx": (
        "29ede223-70e7-41d3-8179-7330b69e9e76",
        "ea70d474515779a1fb2eacc67d22da2318849a252e8d8c0c08c11b578658ccc7",
    ),
}
_FAKE_NEWS_FILE = RAW_DIR / "misinformation" / "amharic" / "Merged _Fakenews_Data (1).xlsx"
_SPLIT_FILES = (("train", "train"), ("validation", "dev"), ("test", "test"))


def _download(url, path, sha256=None):
    """Fetch a file unless it is already present. Existing files are kept."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=120) as response:
            content = response.read()
        partial = path.with_name(path.name + ".part")
        partial.write_bytes(content)
        partial.replace(path)
    if sha256 and hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        raise ValueError(f"checksum mismatch: {path}")
    return path


def _read_tsv(path, **kwargs):
    return pd.read_csv(
        path, sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False, **kwargs
    )


def _afrisenti_oromo():
    """Use only the dev and test files, pooled for our own split.

    At this revision data/orm/train.tsv holds the English training set: all
    11,763 texts are identical to data/eng/train.tsv. It must not be used.
    """
    frame = _afrisenti("orm", "afaan_oromoo", _SPLIT_FILES[1:])
    return frame.assign(split=None)


def _afrisenti(code, language, files=_SPLIT_FILES):
    frames = []
    for split, name in files:
        path = RAW_DIR / "sentiment" / language / f"afrisenti_{code}_{name}.tsv"
        repo, rev = _AFRISENTI
        _download(_HF.format(repo=repo, rev=rev, path=f"data/{code}/{name}.tsv"), path)
        frame = _read_tsv(path).rename(columns={"tweet": "text"})
        frame["label"] = frame["label"].str.strip().str.capitalize()
        frames.append(frame.assign(split=split)[["text", "label", "split"]])
    return pd.concat(frames, ignore_index=True)


def _amharic_hate():
    frames = []
    for split, name in _SPLIT_FILES:
        path = RAW_DIR / "hate_speech" / "amharic" / f"ranlp2023_{name}.tsv"
        repo, rev = _AMHARIC_HATE
        _download(_HF.format(repo=repo, rev=rev, path=f"{name}.tsv"), path)
        frame = _read_tsv(path, header=None, names=["label", "text"])
        frame["label"] = frame["label"].str.strip().str.capitalize()
        frames.append(frame.assign(split=split)[["text", "label", "split"]])
    return pd.concat(frames, ignore_index=True)


def _oromo_hate():
    columns = {}
    for name, (file_id, sha256) in _MENDELEY_FILES.items():
        path = RAW_DIR / "hate_speech" / "afaan_oromoo" / name
        try:
            _download(_MENDELEY.format(file_id), path, sha256)
        except urllib.error.HTTPError as error:
            raise RuntimeError(
                f"Mendeley refused the automatic download (HTTP {error.code}). Open "
                "https://data.mendeley.com/datasets/r2vwjw5rbx/1 in a browser, download "
                f"Posts.xlsx and Labels.xlsx, and save them in {path.parent}."
            ) from error
        sheet = pd.read_excel(path, header=None, dtype=str)
        if sheet.shape[1] != 1:
            raise ValueError(f"{name}: expected one column, found {sheet.shape[1]}")
        columns[name] = sheet[0]
    posts, labels = columns["Posts.xlsx"], columns["Labels.xlsx"]
    if len(posts) != len(labels):
        raise ValueError(f"posts ({len(posts)}) and labels ({len(labels)}) do not align")
    frame = pd.DataFrame({"text": posts, "label": labels.str.strip().str.capitalize()})
    # A header row, if present, is the only row whose label is not a class.
    is_header = ~frame["label"].isin(["Hate", "Free"])
    if is_header.any() and list(frame.index[is_header]) != [0]:
        raise ValueError(f"unexpected labels: {sorted(set(frame.loc[is_header, 'label'].astype(str)))}")
    return frame[~is_header].assign(split=None).reset_index(drop=True)


def _amharic_fake_news():
    if not _FAKE_NEWS_FILE.exists():
        raise FileNotFoundError(
            f"{_FAKE_NEWS_FILE} is missing. Download 'Merged _Fakenews_Data.xlsx' from "
            "github.com/erKrishna26/Amharic-language-FakeNews-detection."
        )
    frame = pd.read_excel(_FAKE_NEWS_FILE, dtype=str)
    frame = frame.rename(columns={"Actual_Post": "text", "Label": "label"})
    frame["label"] = frame["label"].str.strip().str.capitalize()
    return frame.assign(split=None)[["text", "label", "split"]]


_LOADERS = {
    "sentiment_amharic": lambda: _afrisenti("amh", "amharic"),
    "sentiment_afaan_oromoo": _afrisenti_oromo,
    "hate_speech_amharic": _amharic_hate,
    "hate_speech_afaan_oromoo": _oromo_hate,
    "fake_news_amharic": _amharic_fake_news,
}


def load_raw(key):
    if key not in _LOADERS:
        raise ValueError(f"no usable dataset for {key!r}")
    return _LOADERS[key]()
