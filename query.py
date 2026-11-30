import helpers as hp
import json
from collections import namedtuple
import math
import heapq as hq
import helpers as hp
from post_index_creation import create_index_offset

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
        inverted_file.seek(word_offset_dict[tkn])
        line = inverted_file.readline()
        entry = json.loads(line)
        for posting in entry["documents"]:
            tokens_set[entry['word']].append(Posting(posting['document_id'],posting['tf_score'],posting['frequency']))

    return tokens_set

def _similar_document_ids(tokens):
    """
    From a set of tokens, it calls documents_list to get a list of sets.
    Returns a list of all document_ids which have all tokens.
    """

    tokens_set = _get_document_frequencies(tokens)
    if not tokens_set:
        return []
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
            documents_score[document_id] +=weight
    for doc_id, relevance in documents_score.items():
        page_rank = pageranks.get(DOCUMENT_IDS[doc_id],0)
        page_rank = math.log(1 + page_rank) / math.log(1 + max_page_rank)
        documents_score[doc_id] += page_rank
    # Number of results we want to show
    k = 5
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

        # Generate bigrams
        bigrams = [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]

        # Combine unigrams and bigrams
        tokens = tokens + bigrams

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

if __name__ == '__main__':
    word_offset_dict = create_index_offset(hp.INVERTED_INDEX_FILE)
    pageranks = hp.load_json(hp.PAGE_RANKS_FILE)
    max_page_rank = max(pageranks.values())
    DOCUMENT_IDS = hp.load_json(hp.DOC_ID_FILE)
    NUMBER_OF_DOCUMENTS = 0
    with open(hp.STATS_FILE, 'r') as f:
        NUMBER_OF_DOCUMENTS = int(f.read().strip().split()[-1])
    inverted_file = open(hp.INVERTED_INDEX_FILE,'rb') 
    run()
    inverted_file.close()