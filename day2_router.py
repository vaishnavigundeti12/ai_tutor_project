# day2_router.py

def get_topic(student_question):
    # make the question lowercase so it's easier to check
    q = student_question.lower()

    # simple keyword matching - way cheaper than using an LLM!
    if "plant" in q or "sunlight" in q or "food" in q or "photosynthesis" in q:
        return {"chapter": "Plants"}
    
    elif "gravity" in q or "earth" in q or "force" in q:
        return {"chapter": "Gravity"}
    
    elif "mughal" in q or "history" in q or "empire" in q:
        return {"chapter": "Mughals"}
    
    else:
        # if we don't know, return an empty dictionary
        return {}

# let's test if our router works
if __name__ == "__main__":
    test_question = "BLANC, what is gravity?"
    print("Student asked:", test_question)
    
    # run the function
    found_tags = get_topic(test_question)
    print("Router says we should only search for:", found_tags)