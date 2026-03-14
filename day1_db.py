import chromadb
import os

# Create a folder to store our database locally
db_path = os.path.join(os.getcwd(), "local_db")
client = chromadb.PersistentClient(path=db_path)

# Create the master textbook collection
textbook_collection = client.get_or_create_collection(name="india_board_books")

# Dummy data: 3 paragraphs from different subjects
my_paragraphs = [
    "Photosynthesis is how plants use sunlight to make their own food.",
    "Gravity is the force that pulls objects toward the center of the Earth.",
    "The Mughal Empire ruled most of India and Pakistan in the 16th and 17th centuries."
]

# The tags! This is how we will filter later.
chunk_tags = [
    {"subject": "Biology", "chapter": "Plants"},
    {"subject": "Physics", "chapter": "Gravity"},
    {"subject": "History", "chapter": "Mughals"}
]

chunk_ids = ["chunk_1", "chunk_2", "chunk_3"]

# Save to database
textbook_collection.upsert(
    documents=my_paragraphs,
    metadatas=chunk_tags,
    ids=chunk_ids
)

print("Day 1 data saved successfully!")