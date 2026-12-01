import helpers as hp
import json

out_links = {} #{doc_id : number of outlinks}
inverted_links = {} #{doc_id : [doc_ids that point to it]}
page_ranks = {} #{doc_id : pagerank}, written to PAGE_RANKS_FILE with doc_ids as string keys

def get_pagerank(page, d=0.85):
    """
    Get the page rank for a given page
    """

    total = 0.0
    #for every link pointing to this page, add its pagerank / its number of outlinks
    for source in inverted_links.get(page, []):
        total += page_ranks[source] / out_links[source]
    return (1 - d) + d * total

def run_pagerank(d=0.85, tolerance=0.001, max_iter=100):
    """
    Write page ranks into PAGE_RANKS_FILE
    """

    #out_links has every document, including ones nothing links to
    for page in out_links:
        page_ranks[page] = 1.0

    for _ in range(max_iter):
        new_ranks = {page: get_pagerank(page, d) for page in out_links}
        change = sum(abs(new_ranks[p] - page_ranks[p]) for p in out_links)
        page_ranks.update(new_ranks)          # actually move to the next iteration
        if change / len(out_links) < tolerance:
            break
    
    hp.write_file(json.dumps(page_ranks), hp.PAGE_RANKS_FILE)

def _load_outlinks():
    """
    Store each document's number of outlinks into out_links and
    the documents pointing to each document into inverted_links
    """

    with open(hp.OUTLINKS_MODIFIED_FILE, "r") as f:
        for line in f:
            entry = json.loads(line)
            out_links[entry["doc_id"]] = len(entry["links"])
            for doc_id in entry["links"]:
                inverted_links.setdefault(doc_id,[]).append(entry["doc_id"])

def run():
    _load_outlinks()
    run_pagerank()

if __name__ == "__main__":
    run()
    