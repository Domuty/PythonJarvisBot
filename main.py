import time, random

messages = []     # every full message
memory = []       # every word that has been said
word_counts = {}  # how many times each word has been said

def slow_print(text, delay=0.02):
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()

def remember(words):
    for word in words:
        memory.append(word)
        word_counts[word] = word_counts.get(word, 0) + 1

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
