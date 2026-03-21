import chromadb
import os

# Import our router function from yesterday
from day2_router import get_topic

# 1. Connect to our local database
db_path = os.path.join(os.getcwd(), "local_db")
client = chromadb.PersistentClient(path=db_path)
textbook_collection = client.get_collection(name="india_board_books")

def search_with_pruning(student_query):
    print(f"\n--- New Question: '{student_query}' ---")
    
    # 2. Route the question to get the metadata tags (The Traffic Cop)
    filter_tags = get_topic(student_query)
    print(f"Router decided to filter by: {filter_tags}")
    
    # 3. CONTEXT PRUNING: This is the core requirement!
    # If the router found a subject, we use the 'where' parameter to filter.
    if filter_tags:
        results = textbook_collection.query(
            query_texts=[student_query],
            n_results=1,
            where=filter_tags # <-- THIS is the context pruning!
        )
    else:
        # Fallback just in case the router didn't find anything
        results = textbook_collection.query(
            query_texts=[student_query],
            n_results=1
        )
    
    # 4. Extract the exact paragraph we found
    found_text = results["documents"][0][0]
    print(f"Retrieved Paragraph: {found_text}\n")
    return found_text

# Let's test it out!
if __name__ == "__main__":
    # Test 1: A biology question
    search_with_pruning("BLANC, how do plants get their food from sunlight?")
    
    # Test 2: A history question
    search_with_pruning("who ruled the mughal empire?")