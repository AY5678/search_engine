import helpers as hp
import json
from collections import namedtuple
import math
import heapq as hq
import threading
import time
from post_index_creation import create_index_offset

# Guards the shared index file handle (seek + readline) when used from a web server
_file_lock = threading.Lock()

Posting = namedtuple("Posting", ['document_id','tf_score','frequency'])

# gets all similar documents by searching for token and returning all relevant document_ids. 
def _get_document_frequencies(tokens):
    """
    Takes a list of tokens, and finds all documents relating to it.
    Returns a list of sets, each set containing document_ids relating to a token.
    """

    tokens_set = {tkn:[] for tkn in tokens}
    for tkn in tokens_set:
        if tkn not in word_offset_dict:
            continue
<<<<<<< HEAD
        with _file_lock:
            inverted_file.seek(word_offset_dict[tkn])
            line = inverted_file.readline()
=======
        
        inverted_file.seek(word_offset_dict[tkn])
        line = inverted_file.readline()
>>>>>>> c871bb47299058816b2b6128de7e8f12d6350012
        entry = json.loads(line)

        for posting in entry["documents"]:
            tokens_set[entry['word']].append(Posting(posting['document_id'],posting['tf_score'],posting['frequency']))

    return tokens_set

def _similar_document_ids(tokens, k=5):
    """
    From a set of tokens, it calls documents_list to get a list of sets.
    Returns the top k document_ids by score.
    """

    tokens_set = _get_document_frequencies(tokens)
    if not tokens_set:
        return []

    #add tf-idf weights to each doc's relevancy
    documents_score = {}
    for _, documents in tokens_set.items():
        if len(documents) > 0:
            df = NUMBER_OF_DOCUMENTS / len(documents)
            idf = math.log(df)
        else:
            idf = 0

        for posting in documents:
            tf_score = posting.frequency if posting.frequency > 0 else 0
            document_id = posting.document_id
            if document_id not in documents_score:
                documents_score[document_id] = 0 
            weight = ((1 + math.log(tf_score)) * idf)
            documents_score[document_id] += weight

    #add page rank to each doc's relevancy
    for doc_id, relevance in documents_score.items():
        page_rank = pageranks.get(DOCUMENT_IDS[doc_id],0)
        page_rank = math.log(1 + page_rank) / math.log(1 + max_page_rank)
        documents_score[doc_id] += page_rank
<<<<<<< HEAD
=======

    # Number of results we want to show
    k = 5
>>>>>>> c871bb47299058816b2b6128de7e8f12d6350012
    return hq.nlargest(k, documents_score, key=documents_score.get)

@hp.time_decorator
@hp.memory_decorator
def get_urls(tokens):
    """
    Gets the relevant document_ids' urls.
    """

    urls = []
    for doc_id in _similar_document_ids(tokens):
        urls.append(DOCUMENT_IDS[doc_id])
    return urls

def run():
    """
    Gets a query from the user and returns at most 
    the top 5 URLs relating to the query.
    """

    while True:

        # Get user query
        query = input("Please enter your query: ")
        tokens = hp.stem(hp.tokenize(query))
        if query.strip().lower() == 'exit':
            break

        # Get URLs
        print("Related URL's")
        urls = get_urls(tokens)
        if not urls:
            print("No urls found")
            continue
        
        # Print at most 5 of the top URLs
        for url in urls:
            print(url)

        print("Thank you!")

<<<<<<< HEAD
def load_resources():
    """
    Loads the index offsets, page ranks, document ids and stats into module globals.
    Must be called once before querying (the CLI and the web UI both use this).
    """
    global word_offset_dict, pageranks, max_page_rank, DOCUMENT_IDS
    global NUMBER_OF_DOCUMENTS, inverted_file
=======
if __name__ == '__main__':
>>>>>>> c871bb47299058816b2b6128de7e8f12d6350012

    word_offset_dict = create_index_offset(hp.INVERTED_INDEX_FILE)
    pageranks = hp.load_json(hp.PAGE_RANKS_FILE)
    max_page_rank = max(pageranks.values())

    DOCUMENT_IDS = hp.load_json(hp.DOC_ID_FILE)

<<<<<<< HEAD
    with open(hp.STATS_FILE, 'r') as f:
        NUMBER_OF_DOCUMENTS = int(f.read().strip().split()[-1])

    inverted_file = open(hp.INVERTED_INDEX_FILE, 'rb')

def search(query, k=5):
    """
    Used by the web UI. Returns (list_of_urls, elapsed_ms).
    """
    start = time.perf_counter()
    tokens = hp.stem(hp.tokenize(query))
    urls = [DOCUMENT_IDS[doc_id] for doc_id in _similar_document_ids(tokens, k)]
    return urls, (time.perf_counter() - start) * 1000

if __name__ == '__main__':
    load_resources()
=======
    NUMBER_OF_DOCUMENTS = 0
    with open(hp.STATS_FILE, 'r') as f:
        NUMBER_OF_DOCUMENTS = int(f.read().strip().split()[-1])

    inverted_file = open(hp.INVERTED_INDEX_FILE,'rb') 
>>>>>>> c871bb47299058816b2b6128de7e8f12d6350012
    run()
    inverted_file.close()