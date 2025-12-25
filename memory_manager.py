import json
import os
from difflib import get_close_matches

MEMORY_FILE = "memory.json"

def load_memory():
    """Loads memory from the JSON file."""
    if not os.path.exists(MEMORY_FILE):
        return {}
    try:
        with open(MEMORY_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}

def save_memory(memory_data):
    """Saves memory to the JSON file."""
    try:
        with open(MEMORY_FILE, 'w') as f:
            json.dump(memory_data, f, indent=4)
        return True
    except IOError:
        return False

def get_answer(question):
    """
    Searches for an answer to the question in memory.
    Returns the answer if found, otherwise None.
    """
    memory_data = load_memory()
    questions = list(memory_data.keys())
    
    # Check for exact match first
    if question in memory_data:
        return memory_data[question]
    
    # Check for close matches
    matches = get_close_matches(question, questions, n=1, cutoff=0.8)
    if matches:
        return memory_data[matches[0]]
    
    return None

def add_memory(question, answer):
    """Adds a new question-answer pair to memory."""
    memory_data = load_memory()
    memory_data[question] = answer
    return save_memory(memory_data)
