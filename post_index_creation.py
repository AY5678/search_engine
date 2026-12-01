# Meant to contain page rank and offset creation files that should be run after 
# build index, and before query.py

import json
import helpers as hp
import pagerank as pr

def clean_outlinks():
    """
    Removes any links not in corpus, converts the rest to doc ids,
    and saves them to the modified outlinks file
    """

    # needed for pagerank: url -> doc_id (list index in DOC_ID_FILE is the doc id)
    url_to_id = {url: doc_id for doc_id, url in enumerate(hp.load_json(hp.DOC_ID_FILE))}
    with open(hp.OUTLINKS_FILE, 'r', encoding="utf-8") as f:
        with open(hp.OUTLINKS_MODIFIED_FILE, "w", encoding="utf-8") as out:
            for line in f:
                entry = json.loads(line)
                new_links = [url_to_id[link] for link in entry['links'] if link in url_to_id]
                out.write(json.dumps({'doc_id': entry['doc_id'], 'links': new_links}) + '\n')

@hp.memory_decorator
def create_index_offset(file_path):
    """
    Returns a dictionary of index offsets for each term
    """

    offset_dict = {} 
    offset = 0

    with open(file_path,'rb') as file:
        for line in file:
            entry = json.loads(line)
            key = entry["word"]
            offset_dict[key] = offset
            offset += len(line)
            
    return offset_dict


if __name__ == '__main__':
    clean_outlinks()
    pr.run()