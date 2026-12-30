import time, random
from itertools import combinations

messages = []     # every full message
memory = []       # every word that has been said
word_counts = {}  # how many times each word has been said
message_counts = {}  # how many messages each word has been in
pair_counts = {}     # how many messages each pair of words has shared

def slow_print(text, delay=0.02):
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()

def remember(words):
    for word in words:
        memory.append(word)
        word_counts[word] = word_counts.get(word, 0) + 1

    unique_words = sorted(set(words))
    for word in unique_words:
        message_counts[word] = message_counts.get(word, 0) + 1
    for pair in combinations(unique_words, 2):
        pair_counts[pair] = pair_counts.get(pair, 0) + 1

def relation(word1, word2):
    """0.00 = never in the same message, 2.00 = always in the same message"""
    together = pair_counts.get(tuple(sorted([word1, word2])), 0)
    if together == 0:
        return 0.0
    return 4 * together / (message_counts[word1] + message_counts[word2])

def show_relations(words, limit=10):
    """Show the strongest relations for the words that were just said"""
    pairs = [pair for pair in pair_counts if pair[0] in words or pair[1] in words]
    pairs.sort(key=lambda pair: relation(*pair), reverse=True)
    for word1, word2 in pairs[:limit]:
        slow_print(f"{word1} + {word2}: {relation(word1, word2):.2f}")

slow_print("Hi, I'm Jarvis Model 1.01, I am a Simple Chatbot who is currently not fully developed but I'll do my best\nHow can I help you today?")

while True:
    user_input = input("\n>...")
    messages.append(user_input)

    user_input = user_input.lower()
    user_input = user_input.split()
    user_input = [word.strip(".,!?\"") for word in user_input]
    user_input = [word for word in user_input if word]

    if user_input == ["bye"]:
        slow_print("Goodbye!")
        break

    remember(user_input)

    for word, count in word_counts.items():
        slow_print(f"{word}: {count}")

    show_relations(user_input)
