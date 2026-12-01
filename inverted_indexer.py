#inverted_indexer.py

import json

class InvertedIndexer:
    """
    Class representing the indexer that interacts with the
    inverted index in inverted_index.csv

    Utilizes inverted indexing
    """

    def __init__(self):
        """
        Initalize an empty inverted index
        """

        self.inverted_index = {}
        self.links = {}


    def index(self, document_id, counters, forward_links):
        """
        Given a document id, its per-category Counters of stemmed words
        ("title", "heading", "bold", "normal"), and all the links it points to,
        adds it to the inverted index
        """

        title, heading, bold, normal = (counters["title"], counters["heading"],
                                        counters["bold"], counters["normal"])

        for word in title.keys() | heading.keys() | bold.keys() | normal.keys():

            #Total occurrences across every category
            freq = title[word] + heading[word] + bold[word] + normal[word]

            #Extra weight for important text, ratio 6:2:1 (title:heading:bold)
            important_score = 6 * title[word] + 2 * heading[word] + bold[word]

            #Posting field order: [doc_id, freq, important_score]
            self.inverted_index.setdefault(word, []).append(
                [document_id, freq, important_score])

        #Store forward links found in the document to write to file later
        self.links[document_id] = forward_links

    def upload_index(self, inverted_index_path, links_path):
        """
        Uploads the current index to the given file path
        """

        with open(inverted_index_path, "w", encoding = "utf-8") as file:

            #Create an entry for each word and document frequency list pairing
            for word in sorted(self.inverted_index):
                documents_info = self.inverted_index[word]
                document_frequencies = {"word" : word, "documents" : documents_info}

                #Add the new entry to its corresponding json entry
                file.write(json.dumps(document_frequencies) + '\n')

            self.inverted_index = {}

        with open(links_path, "w", encoding='utf-8') as file:

            #Create an entry for each document id and outlinks pairing
            for doc_id in sorted(self.links):

                links_info = self.links[doc_id]
                links_freq = {"doc_id" : doc_id, "outlinks" : links_info}

                #Add the new entry to its corresponding json entry
                file.write(json.dumps(links_freq) + '\n')

            self.links = {}