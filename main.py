import time, random
from itertools import combinations

# One message per line, with a blank line between conversations
conversations = """
hey how are you
i'm good, how about you
pretty good, just a little tired
did you stay up late
yeah i was playing games all night

hi what's your name
my name is jarvis, what's yours
i'm alex
nice to meet you alex

hello
hey, how's it going

hi
hi there, how are you
good
glad to hear it, what are you up to

what's up
not much, what's up with you

how was your day
pretty good, how was yours

bye
bye, talk to you soon

thanks
you're welcome

yes
okay, cool

no
okay, no problem

what are you doing today
not much, just relaxing at home
want to hang out later
sure, what time works for you
how about after lunch

i'm so bored
want to hear a joke
sure, tell me a joke
why did the computer get cold, it left its windows open
that was a bad joke
sorry, i'm still working on my jokes

want to hear a joke
yes
why did the computer get cold, it left its windows open
haha that's funny
thanks, i have a lot of bad jokes

want to hear a joke
no
okay, want to talk about music instead
yes
what kind of music do you like
rock
rock is great, who's your favorite band

want to hang out later
yes
great, what time works for you

want to hang out later
no
that's okay, maybe another time

what's your favorite food
i like pizza, what about you
i love tacos
tacos are great, what do you put on them
cheese and hot sauce

how was school today
it was okay, i had a math test
did you do well on the test
i think so, i studied a lot
good job, studying a lot helps

i had a bad day
i'm sorry, what happened
i lost my favorite hat
that's rough, where did you last see it
maybe at my friend's house

do you like music
yes, i listen to music every day
what kind of music do you like
mostly rock, what about you
i like rap and rock

what's the weather like
it's cold and raining
i hate the rain
me too, i like it when it's sunny

i have to go now
okay, talk to you later
thanks for the help
you're welcome, have a good night
bye, see you tomorrow
bye, talk to you soon
"""

messages = []
memory = []
word_counts = {}
message_counts = {}  # how many messages each word has been in
pair_counts = {}     # how many messages each pair of words has shared
replies = []         # (the line before, words in a line, the line after)
last_reply = ""      # the last thing Jarvis said

# Words that mean the same thing
same_words = {
    "yeah": "yes", "yep": "yes", "yup": "yes", "sure": "yes", "ok": "yes", "okay": "yes",
    "nope": "no", "nah": "no",
}

def slow_print(text, delay=0.02):
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()

def clean(text):
    text = text.lower().replace("'", "").replace("’", "")
    words = [word.strip(".,!?\"") for word in text.split()]
    return [same_words.get(word, word) for word in words if word]

def remember(words):
    for word in words:
        memory.append(word)
        word_counts[word] = word_counts.get(word, 0) + 1

    unique_words = sorted(set(words))
    for word in unique_words:
        message_counts[word] = message_counts.get(word, 0) + 1
    for pair in combinations(unique_words, 2):
        pair_counts[pair] = pair_counts.get(pair, 0) + 1

# 0.00 = never in the same message, 2.00 = always in the same message
def relation(word1, word2):
    together = pair_counts.get(tuple(sorted([word1, word2])), 0)
    if together == 0:
        return 0.0
    return 4 * together / (message_counts[word1] + message_counts[word2])

# Learn which line follows which
def learn(text):
    for chat in text.strip().split("\n\n"):
        lines = chat.split("\n")
        for line in lines:
            remember(clean(line))
        for before, line, after in zip([None] + lines, lines, lines[1:]):
            replies.append((before, set(clean(line)), after))

# 0 = nothing in common, 1 = same words. Rare words matter more
def similarity(words1, words2):
    shared = sum(1 / word_counts[word] for word in words1 & words2)
    total = sum(1 / word_counts[word] for word in words1 | words2)
    return shared / total

# Find the most similar line and answer with what came after it
def get_reply(words):
    best_score = 0
    best_replies = []
    for before, line_words, after in replies:
        score = similarity(set(words), line_words)
        if score < 0.2:  # raise this to make Jarvis pickier
            continue
        if before == last_reply:
            score += 1    # this line answers what Jarvis just said
        elif before is not None:
            score -= 0.1  # this line is from the middle of another chat
        if score > best_score:
            best_score = score
            best_replies = [after]
        elif score == best_score:
            best_replies.append(after)
    if not best_replies:
        return "I don't know about that yet."
    return random.choice(best_replies)

learn(conversations)

slow_print("Hi, I'm Jarvis Model 1.01, I am a Simple Chatbot who is currently not fully developed but I'll do my best\nHow can I help you today?")

while True:
    user_input = input("\n>...")
    messages.append(user_input)

    user_input = clean(user_input)
    if not user_input:
        continue

    remember(user_input)
    last_reply = get_reply(user_input)
    slow_print(last_reply)
