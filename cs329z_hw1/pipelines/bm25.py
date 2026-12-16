from cs329z_hw1.tokenizer import tokenize
import math

def bm25_build(docs: list[str]) -> dict:
    """
    Build a BM25 index from a list of documents.

    Args:
        docs (list[str]): A list of documents to build the BM25 index from.

    Returns:
        dict[str, Any]: The BM25 index built from the input documents.
    """
    dos_lens = []
    bm25_index = {
        "inverted_index": {},
        "doc_lengths": dos_lens,
        "N": len(docs),
        "avgdl": 0.0,
    }
    for index, doc in enumerate(docs):
        if not isinstance(doc, str):
            raise ValueError("All documents must be strings.")
        doc_list = tokenize(doc)
        dos_lens.append(len(doc_list))
        for term in doc_list:
            if term not in bm25_index["inverted_index"]:
                bm25_index["inverted_index"][term] = {}
            if index not in bm25_index["inverted_index"][term]:
                bm25_index["inverted_index"][term][index] = 0
            bm25_index["inverted_index"][term][index] += 1

    bm25_index["avgdl"] = sum(dos_lens) / len(dos_lens) if dos_lens else 0.0

    return bm25_index

def bm25_search(index: dict, query: str, k: int) -> list[tuple[int, float]]: 
    """
    Search the BM25 index for the top k documents matching the query.

    Args:
        index (dict): The BM25 index to search.
        query (str): The query string to search for.
        k (int): The number of top documents to return.

    Returns:
        list[tuple[int, float]]: A list of tuples containing the document index and its BM25 score.
    """
    if not isinstance(query, str):
        raise ValueError("Query must be a string.")
    if not isinstance(k, int) or k <= 0:
        raise ValueError("k must be a positive integer.")

    query_terms = tokenize(query)
    unique_query_terms = set(query_terms)
    scores = {}
    N = index["N"]
    avgdl = index["avgdl"]
    inverted_index = index["inverted_index"]
    doc_lengths = index["doc_lengths"]

    for term in unique_query_terms:
        if term in inverted_index:
            df = len(inverted_index[term])
            idf = math.log((N - df + 0.5) / (df + 0.5) + 1)
            for doc_id, tf in inverted_index[term].items():
                dl = doc_lengths[doc_id]
                score = idf * ((tf * (1.5 + 1)) / (tf + 1.5 * (1 - 0.75 + 0.75 * dl / avgdl)))
                if doc_id not in scores:
                    scores[doc_id] = 0.0
                scores[doc_id] += score

    sorted_scores = sorted(scores.items(), key=lambda x: (-x[1], x[0]))
    return sorted_scores[:k]