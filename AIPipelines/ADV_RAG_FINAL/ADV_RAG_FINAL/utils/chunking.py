from constants.constants import SPLIT_SIZE, FILTER_TOKEN_COUNT
import re
from tqdm.auto import tqdm #(for progress bar)


def split_pages(text: str) -> list[str]:  # split page_content into a list of string based on the split_size
    split_size = SPLIT_SIZE
    i = 0
    return [text[i:i + split_size] for i in range(0, len(text), split_size)]


def split_pages_function(pages_and_texts: list[dict]) -> list[dict]:
    new_pages_and_texts = []
    for page in tqdm(pages_and_texts):
        if 'text' in page: 
            new_page = page.copy()  # make a copy to avoid modifying the original dictionary
            new_page['text_chunks'] = split_pages(page['text'])
            del new_page['text']
            new_pages_and_texts.append(new_page)
        else:
            print("Warning: Missing 'text' key in page:", page)
    return new_pages_and_texts


def get_chunks_from_pages(new_pages_and_texts):
    pages_and_texts_chunks = []
    for page in new_pages_and_texts:
        for chunk in page['text_chunks']:
            pages_and_texts_chunks.append({'page_number': page['page_number'],
                                          'page_char_count': len(chunk), 
                                          'page_token_count': len(chunk) / 4,
                                          'page_word_count': len(chunk.split(' ')),
                                          'text': chunk.strip()})
    return pages_and_texts_chunks
        

#########################################################################################

def chunking(json_data):

    pages_and_texts = json_data['pages']

    new_pages_and_texts = split_pages_function(pages_and_texts)

    pages_and_texts_chunks = get_chunks_from_pages(new_pages_and_texts)

    pattern = r"^.*?\."
    # overlapping the chunks to each others 
    for i in range(len(pages_and_texts_chunks) - 1):    
        next_page = pages_and_texts_chunks[i + 1]['text']
        match = re.search(pattern, next_page)
        if match:
            result = match.group(0)
            pages_and_texts_chunks[i]['text'] += result # add to the current page from the next page..
            pages_and_texts_chunks[i + 1]['text'] = re.sub(re.escape(result), "", pages_and_texts_chunks[i + 1]['text'], count = 1) # remove from the next page..


    # filtering the chunks with very less token count...
    chunks = []
    for chunk in pages_and_texts_chunks:
        if chunk['page_token_count'] > FILTER_TOKEN_COUNT:
            chunks.append(chunk)


    return chunks





