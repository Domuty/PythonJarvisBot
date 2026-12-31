"""Spell check and auto correct for Jarvis. The words and how often people use them are in spelling.txt."""
import math
import re

WORDS_FILE = "spelling.txt"
counts = {}        # how often each word is used
groups = {}        # words by length, so he only looks at ones that could fit
allowed = set()    # words Jarvis knows that aren't in the dictionary, like messi and minecraft

# The ones people get wrong the most, or that are too far off to guess
common_mistakes = dict(pair.split("=") for pair in """teh=the hte=the taht=that thta=that adn=and nad=and becuase=because becasue=because becuz=because bcuz=because cuz=because coz=because bc=because
definately=definitely definitly=definitely defiantly=definitely defenitely=definitely recieve=receive beleive=believe belive=believe freind=friend frend=friend wierd=weird alot=a_lot aswell=as_well
seperate=separate untill=until tommorow=tomorrow tommorrow=tomorrow tomorow=tomorrow tmrw=tomorrow tonite=tonight probly=probably prolly=probably probaly=probably prob=probably basicly=basically
realy=really rly=really truely=truly wich=which wih=with wiht=with whit=with thier=their theyre=they're ther=there wether=whether wen=when wat=what waht=what whta=what wut=what wht=what
hwo=how howw=how whoo=who becouse=because pleese=please plese=please thnaks=thanks thansk=thanks tahnks=thanks thx=thanks ty=thanks yuo=you yoru=your yuor=your youre=you're ur=your
langauge=language langage=language grammer=grammar calender=calendar beggining=beginning begining=beginning occured=occurred accross=across adress=address arguement=argument
enviroment=environment goverment=government happend=happened intresting=interesting intrested=interested knowlege=knowledge neccessary=necessary necesary=necessary noticable=noticeable
persue=pursue posible=possible prefered=preferred priviledge=privilege remeber=remember rember=remember rythm=rhythm shcool=school skool=school sucess=success succesful=successful
suprise=surprise suprised=surprised tounge=tongue vaccum=vacuum writting=writing wrting=writing writen=written yesturday=yesterday kno=know noe=know nuthin=nothing sumthing=something smth=something
somthing=something sumone=someone evrything=everything everthing=everything evryone=everyone anythng=anything exept=except excercise=exercise favrite=favorite favorit=favorite favourte=favorite
gud=good goood=good gooood=good helo=hello hellow=hello heyy=hey heyyy=hey hii=hi hiii=hi bak=back luv=love lik=like liek=like kewl=cool plz=please pls=please pelase=please
pyhton=python phyton=python pyton=python pythn=python pythin=python htlm=html hmtl=html websit=website webiste=website wesbite=website wbesite=website calulator=calculator calculater=calculator
calcualtor=calculator calculatr=calculator caculator=calculator yu=you thnk=thank tel=tell wether=weather weathr=weather puter=computer computr=computer restraunt=restaurant resturant=restaurant resteraunt=restaurant jokee=joke luch=lunch bleu=blue gaol=goal wnat=want funy=funny javscript=javascript javasript=javascript shotout=shootout progam=program programing=programming porgram=program fucntion=function funtion=function funciton=function functoin=function varible=variable varaible=variable variabel=variable
lsit=list dictonary=dictionary dictionery=dictionary pirnt=print pritn=print retrun=return improt=import whiel=while flase=false ture=true gmae=game gaem=game geussing=guessing gessing=guessing
passowrd=password pasword=password passwrod=password foto=photo picutre=picture pciture=picture backgroud=background backround=background butotn=button buton=button colr=color footbal=football
soccor=soccer soccar=soccer socer=soccer golie=goalie penelty=penalty minecarft=minecraft mincraft=minecraft fortnight=fortnite fornite=fortnite robolx=roblox messie=messi""".split())

# Chat words that are fine the way they are
slang = set("""lol lmao lmfao omg idk idc ngl tbh imo btw brb gtg nvm rn fr ong bruh bro sis fam yall ya yea yeah yep yup nah nope nope ok okay kk sup yo hbu wbu wyd wya hmu ily smh ikr irl afk gg ez op noob pog
sus lowkey highkey vibe vibes rizz skibidi gyatt sigma cringe based bet cap goat goated lit fire dope sick bussin slay drip mid npc dm dms pfp selfie emoji meme memes tiktok youtube insta instagram snapchat snap discord
twitch reddit google wifi app apps laptop iphone ipad android xbox playstation ps nintendo wii pc fps rpg mmo dlc xp hp mp npcs nerf buff im ive ill id dont cant wont isnt arent wasnt werent didnt doesnt hasnt havent couldnt
wouldnt shouldnt whats wheres whos hows thats theres heres lets theyll theyve youll youve gonna wanna gotta kinda sorta dunno lemme gimme gn gm ttyl cya nm hw tmr fav haha hahaha hehe hmm hmmm umm uh uhh um hm mhm ew eww yay woah whoa
u r y n k thx ty np js css html html5 csv json xml sql php api apis url urls http https regex numpy pandas pygame tkinter turtle github vercel codex jarvis stark python elif def init str int float bool dict tuple args kwargs lambda async await
enum len sqlite asyncio argv csv datetime localstorage navbar svg canvas iframe href src img div ul ol li tr td th px rem flexbox psg messi neymar mbappe ronaldo minecraft fortnite roblox pokemon mario zelda goalie ai chatbot wordle hangman tictactoe
blackjack sudoku minesweeper battleship tamagotchi fizzbuzz fibonacci palindrome wbu lets app tik tok ui ux gpu cpu ram usb pdf gif jpg png mp3 mp4 faq diy asap vs etc aka bot bots yum aww awww nah anime manga ramen boba hoodie sneakers podcast podcasts blog vlog vlogs livestream stream streamer streamers gamer gamers noobs
clickbait playlist playlists hashtag screenshot screenshots wifi bluetooth chromebook macbook airpods smartwatch spotify netflix disney marvel lego nerf nike adidas gatorade doritos oreo oreos takis starbucks mcdonalds chipotle uber doordash paypal
i'm i'll i've i'd you're you'll you've you'd he's he'll he'd she's she'll she'd it's it'll we're we'll we've we'd they're they'll they've they'd that's there's here's what's who's where's how's when's why's let's don't doesn't didn't can't couldn't
won't wouldn't shouldn't isn't aren't wasn't weren't haven't hasn't hadn't ain't y'all o'clock""".split())

# Rude words are left alone, and he never suggests one
rude = re.compile(r"fuck|shit|bitch|ass(hole)?$|damn|crap|dick|piss|sex|porn|nude|suicid")

near_keys = {}
for row, shift in (("qwertyuiop", 0), ("asdfghjkl", 0.3), ("zxcvbnm", 0.8)):
    for spot, letter in enumerate(row):
        near_keys[letter] = ("qwertyuiop asdfghjkl zxcvbnm".split().index(row), spot + shift)
vowels = "aeiouy"


def load(extra=()):
    """Read the dictionary. extra is the words Jarvis already knows."""
    try:
        with open(WORDS_FILE, encoding="utf-8") as file:
            for line in file:
                if not line.startswith("#"):
                    word, count = line.split()
                    counts[word] = int(count)
    except OSError:
        pass
    allowed.update(slang)
    for word in extra:
        word = word.lower()
        if word.isalpha() and len(word) > 2:
            if word not in counts and not rude.search(word):
                allowed.add(word)
    for word in list(counts) + [word for word in allowed if len(word) > 3 and word not in counts]:
        counts.setdefault(word, 3000)
        groups.setdefault(len(word), []).append(word)

def known(word):
    word = word.lower()
    return word in counts or word in allowed or bool(rude.search(word)) or word.endswith("'s") and known(word[:-2]) or word.endswith("s") and len(word) > 3 and word[:-1] in allowed

def cost(typed, word, limit):
    """How big a slip it would take to type this instead of the word. Small slips cost less."""
    before, row = None, [i * 0.9 for i in range(len(word) + 1)]
    for i, a in enumerate(typed, 1):
        new = [i * 0.9]
        for j, b in enumerate(word, 1):
            close = a in near_keys and b in near_keys and abs(near_keys[a][0] - near_keys[b][0]) <= 1 and abs(near_keys[a][1] - near_keys[b][1]) <= 1.1
            step = row[j - 1] + (0 if a == b else 0.7 if close or a in vowels and b in vowels else 1.1)
            extra = 0.5 if i > 1 and typed[i - 2] == a else 0.9                              # a letter too many
            missing = 0.5 if j > 1 and word[j - 2] == b else 0.7 if b in vowels else 0.9     # a letter left out
            step = min(step, row[j] + extra, new[j - 1] + missing)
            if before and j > 1 and a == word[j - 2] and typed[i - 2] == b and a != b:
                step = min(step, before[j - 2] + 0.35)                                            # two letters swapped
            new.append(step)
        if min(new) > limit:
            return 9
        before, row = row, new
    return row[-1] + (0.6 if typed[0] != word[0] else 0)

remembered = {}

def best(word, usual=()):
    """The word you probably meant, or "" if he isn't sure. usual is words that fit the chat."""
    word = word.lower()
    if word in remembered and not usual:
        return remembered[word]
    limit = 0.75 if len(word) < 4 else 1.15 if len(word) < 6 else 1.7 if len(word) < 9 else 2.3
    letters, found = set(word), []
    for size in range(len(word) - 2, len(word) + 3):
        for other in groups.get(size, ()):
            if len(letters ^ set(other)) > 4 or other[0] != word[0] and other[1:2] != word[1:2] and other[0] != word[1:2]:
                continue
            slip = cost(word, other, limit)
            if slip <= limit:
                found.append((slip * 3.4 - math.log10(counts[other] + 1) - (0.8 if other in usual else 0), other))
    answer = ""
    if found:
        found.sort()
        # With a short word, only trust it if one answer is clearly better
        if len(word) > 4 or len(found) == 1 or found[1][0] - found[0][0] > 0.35:
            answer = found[0][1]
    if not usual:
        remembered[word] = answer
    return answer

def split_up(word):
    """howareyou -> how are you"""
    tiny = {"a", "i"}
    options = {0: (0, [])}
    for end in range(1, len(word) + 1):
        for start in range(max(0, end - 14), end):
            piece = word[start:end]
            if start in options and (piece in counts and counts[piece] > 60000 and len(piece) > 1 or piece in tiny):
                score = options[start][0] + 9.2 - math.log10(counts.get(piece, 1)) + (1.5 if len(piece) == 1 else 0)
                if end not in options or score < options[end][0]:
                    options[end] = (score, options[start][1] + [piece])
    pieces = options.get(len(word), (0, []))[1]
    return " ".join(pieces) if 1 < len(pieces) <= 4 and len(word) / len(pieces) >= 2.6 else ""

def fix_word(word, usual=()):
    """A corrected word, or the same one if it's fine or he can't tell."""
    lower = word.lower()
    if lower in common_mistakes:
        return common_mistakes[lower].replace("_", " ")
    if lower.endswith("ys") and lower[-3:-2] not in vowels and known(lower[:-2] + "ies"):
        return lower[:-2] + "ies"   # hobbys -> hobbies
    if known(lower):
        return word
    # sooooo -> so, yessss -> yes, gooood -> good
    if re.search(r"(.)\1\1", lower):
        for size in (2, 1):
            shorter = re.sub(r"(.)\1{2,}", lambda run: run[1] * size, lower)
            if known(shorter):
                return shorter
            if shorter in common_mistakes:
                return common_mistakes[shorter].replace("_", " ")
        lower = re.sub(r"(.)\1{2,}", r"\1\1", lower)
    if len(lower) < 3 or re.search(r"[^a-z']", lower) or not re.search(r"[aeiouy]", lower) and len(lower) < 5:
        return word
    pieces = split_up(lower) if len(lower) > 5 else ""
    close = best(lower, usual)
    if pieces and (not close or cost(lower, close, 3) > 1):
        return pieces
    return close or word

# Names and things you're teaching him come after these, so he leaves them alone
names_after = re.compile(r"\b(?:name(?: is|'?s)|names|call(?:ed)?(?: me| him| her| it| them)?|named|i'?m from|username|nickname(?: is)?|who(?: is|'?s| are| was)|what(?: is|'?s| are)(?: an?| the)?|how old (?:is|was|are)|how tall is|when (?:did|was|is)|where (?:is|was)|tell me about|look up|search(?: for| the web for)?|define|spell|meaning of|titled|says?|saying|play(?:er|s) (?:is|named))$", re.I)

def correct(text, usual=(), sure=lambda word: False):
    """Fix the spelling in a message. Returns (the fixed message, what changed).
    sure(word) can say a word is real even if the dictionary doesn't have it."""
    done, changed, quiet, quiet_name = "", [], 0, False
    for piece in re.finditer(r"\S+|\s+", text):
        chunk = piece[0]
        found = re.fullmatch(r"([(\"'“]*)([A-Za-z][A-Za-z'’]*)([)\"'”.,!?:;]*)", chunk)
        if not found:
            done += chunk
            continue
        start, word, end = found.groups()
        name_like = word[0].isupper() and done.strip() and not done.strip().endswith((".", "!", "?")) and not text.isupper()
        if names_after.search(done.strip()):
            quiet = 3      # a name can be a few words long
            quiet_name = not re.search(r"(who|what|old|tall|where|when|about|search|for|up)\W*(is|'?s|are|was|did)?\s*(an?|the)?$", done.strip(), re.I)
        plain = word.replace("’", "'")
        if plain.lower() in common_mistakes and not name_like:
            fixed = fix_word(plain, usual)
        elif name_like or sure(plain.lower()):
            fixed = plain
        elif quiet:
            # Still fix a tiny slip in a name he knows, like mesi
            fixed = plain
            if not known(plain) and not quiet_name and len(plain) > 3:
                names = sorted((cost(plain.lower(), name, 0.75), name) for name in allowed if abs(len(name) - len(plain)) < 2 and name[0] == plain[0].lower())
                guess = best(plain, usual)
                if names and names[0][0] <= 0.6:
                    fixed = names[0][1]
                elif guess and cost(plain.lower(), guess, 1) <= (0.9 if re.match(r"what", text, re.I) and len(plain) > 4 else 0.4):   # a small slip, like spcae
                    fixed = guess
        else:
            fixed = fix_word(plain, usual)
        quiet = 0 if end else max(0, quiet - 1)
        if fixed.lower() != plain.lower():
            changed.append((word, fixed))
            word = fixed.capitalize() if word[0].isupper() and not word.isupper() else fixed.upper() if word.isupper() and len(word) > 1 else fixed
        done += start + word + end
    return done, changed
