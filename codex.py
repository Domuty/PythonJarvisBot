"""Jarvis Codex: the model that writes, runs, fixes and explains Python.

main.py loads this file. What he knows is in codex_library.txt, codex_python.txt and codex_reference.txt.
codex_html.py is the part of him that does web pages.
"""
import ast
import builtins
import difflib
import importlib
import inspect
import io
import keyword
import math
import re
import sys
import time
import tokenize
import traceback

import codex_html as web

LIBRARY_FILES = ["codex_library.txt", "codex_python.txt"]
REFERENCE_FILE = "codex_reference.txt"
FILE_NAME = "<your code>"
RUN_SECONDS = 10       # a program that runs longer than this without asking for input gets stopped
MOST_SECONDS = 120     # even with waiting, nothing runs longer than this without asking for input
MAX_OUTPUT = 20000     # letters a program can print before it gets stopped

programs, lessons, errors, challenges, languages, words, recipes, reference = [], [], [], [], {}, {}, [], {}

last = {"code": "", "program": None, "fixed": "", "error": "", "challenge": None, "printed": 0}
session = {"__name__": "__main__"}   # what your code has made so far, like variables and functions
web.note = lambda step: note(step)
note = lambda step: None             # main.py swaps this for the one that shows his thinking


# ---------- Loading what he knows ----------

def read_recipes(text):
    found = []
    for part in re.split(r"(?:^|\n)\? ", text)[1:]:
        head, _, code = part.partition("\n")
        name, _, others = head.partition(" | ")
        found.append({"name": name, "ways": [name] + [way for way in others.split(", ") if way], "code": code.strip("\n")})
    return found

def load_library():
    for name in LIBRARY_FILES:
        try:
            with open(name, encoding="utf-8") as file:
                load_parts(file.read())
        except OSError:
            pass
    web.load_library(read_recipes)

def load_parts(text):
    for block in re.split(r"\n(?=@@ )", text)[1:]:
        head, _, body = block.partition("\n")
        kind, *parts = [part.strip() for part in head[3:].split("|")]
        body = body.strip("\n")
        if kind == "program":
            programs.append({"name": parts[0], "words": key_words(parts[0] + " " + parts[1]), "about": parts[2], "code": body})
        elif kind == "lesson":
            about, _, code = body.partition("\n---\n")
            lessons.append({"name": parts[0], "words": parts[1].split(", "), "about": about, "code": code})
        elif kind == "challenge":
            tests, hint, solution = body.split("\n---\n")
            challenges.append({"name": parts[0], "function": parts[1], "task": parts[2], "tests": tests.split("\n"), "hint": hint, "code": solution})
        elif kind == "language":
            languages[parts[0].lower()] = {"title": parts[0], "code": dict(re.findall(r"# (.+?):\n(.*?)(?=\n# |\Z)", body, re.S))}
        elif kind == "recipes":
            recipes.extend(read_recipes(body))
        elif kind == "errors":
            errors[:0] = [line.split(" => ", 1) for line in body.split("\n") if line]  # newer ones are more exact, so they go first
        elif kind == "words":
            for line in body.split("\n"):
                names, about = line.split(" = ", 1)
                for name in names.split(", "):
                    words[name] = about


# ---------- Understanding what you typed ----------

filler = set("""a an the me my i you your please can could would will jarvis codex hey ok okay to that this it is are of for with and in on some
make write code create build generate give show want need program script app python simple basic easy small little cool new do does how something thing one
from between up out about be by has have into its there they he she who them their person people user where using use which where when so just like get lets let us s im i'm project version kind type maker creator thing tool first""".split())

same = {"rps": "rock paper scissors", "passwords": "password", "maths": "math", "timer": "countdown timer", "todo": "todo", "noughts": "tic tac toe", "tictactoe": "tic tac toe",
        "8ball": "magic 8 ball", "numbers": "number", "words": "word", "letters": "letter", "games": "game", "guess": "guessing", "lists": "list", "loops": "loop",
        "functions": "function", "strings": "string", "dict": "dictionary", "dictionaries": "dictionary", "classes": "class", "vars": "variable", "variables": "variable",
        "calc": "calculator", "calculates": "calculator", "calculate": "calculator", "converts": "converter", "convert": "converter", "checks": "checker", "check": "checker",
        "counts": "counter", "count": "counter", "sorts": "sort", "sorting": "sort", "reverses": "reverse", "reversed": "reverse", "picks": "picker", "pick": "picker",
        "rolls": "roll", "roller": "roll", "die": "dice", "flips": "flip", "flipper": "flip", "primes": "prime", "vowels": "vowel", "encrypt": "cipher", "encryption": "cipher",
        "football": "soccer", "teams": "team", "names": "name", "quizzes": "quiz", "trivia": "quiz", "average": "average", "mean": "average", "biggest": "largest", "highest": "largest",
        "max": "largest", "generates": "generator", "stories": "story", "patterns": "pattern", "stars": "star", "triangles": "triangle", "grades": "grade", "solve": "solver", "solves": "solver", "fibonnaci": "fibonacci",
        "fibonaci": "fibonacci", "temperature": "temperature", "fahrenheit": "fahrenheit", "celcius": "celsius", "tables": "table", "times": "multiplication", "webpage": "website", "html": "website"}

def key_words(text):
    text = re.sub(r"\bto[ -]do\b", "todo", re.sub(r"[^a-z0-9' -]", " ", text.lower())).replace("-", " ")
    found = " ".join(same.get(word, word) for word in text.split()).split()
    return [word for word in found if word not in filler and not word.isdigit()]

def stem(word):
    """sorting, sorted and sorts all count as sort"""
    for ending in ("ing", "ies", "ed", "es", "s"):
        if word.endswith(ending) and len(word) - len(ending) > 2 and not word.endswith("ss"):
            word = word[:-len(ending)] + ("y" if ending == "ies" else "")
            break
    return word[:-1] if len(word) > 3 and (word[-1] == word[-2] or word[-1] == "e") else word

small_words = set("a an the me my i you your please can could would jarvis codex hey to that this it is are of for with do does how python html html5 css page website web use using way code some make show give want need write in on".split())
swap_words = {"dictionaries": "dictionary", "dict": "dictionary", "dicts": "dictionary", "str": "string", "text": "string", "delete": "remove", "erase": "remove", "biggest": "max", "largest": "max", "highest": "max", "smallest": "min", "lowest": "min", "picture": "image", "photo": "image", "pic": "image", "colour": "color", "alphabetically": "sort", "order": "sort", "contains": "check", "mean": "average", "elements": "item", "element": "item", "items": "item", "values": "value", "array": "list", "combine": "join", "merge": "join", "concatenate": "join", "folder": "directory", "webpage": "page", "nav": "navbar", "scrolling": "moving"}
weights = {}

def recipe_words(text):
    return {stem(swap_words.get(word, word)) for word in re.findall(r"[a-z0-9_@:=]+", text.lower().replace("'", "")) if word not in small_words}

def find_recipe(request, options, limit=0.7):
    """The how-to that's closest to what you asked, if one is close enough."""
    asked = recipe_words(request)
    if not asked or not options:
        return None
    key = id(options)
    if key not in weights:
        counts = {}
        for option in options:
            option["sets"] = [recipe_words(way) for way in option["ways"]]
            for word in set().union(*option["sets"]):
                counts[word] = counts.get(word, 0) + 1
        weights[key] = {word: 1 / count ** 0.35 for word, count in counts.items()}
    weigh = lambda words: sum(weights[key].get(word, 1) for word in words)
    best = max(options, key=lambda option: max(2 * weigh(asked & way) / ((weigh(asked) + weigh(way)) or 1) for way in option["sets"]))
    best_score = max(2 * weigh(asked & way) / ((weigh(asked) + weigh(way)) or 1) for way in best["sets"])
    return best if best_score >= limit else None

def straighten(code):
    """Phones type curly quotes, which Python can't read."""
    for curly, plain in {"“": '"', "”": '"', "‘": "'", "’": "'", "…": "...", "–": "-", "—": "--", "\u00a0": " ", "⏎": "\n", "\t": "    "}.items():
        code = code.replace(curly, plain)
    return re.sub(r"^```(?:python|py)?\n|\n?```$", "", code.strip("\n"))

def looks_like_code(text):
    code = straighten(text)
    if re.fullmatch(r"\s*\w+\s*", code) and code.strip() not in session or re.search(r"^\w+ \(", code) and "\n" not in code and not code.startswith("print"):
        return False
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return bool(re.match(r"\s*(print\s*\(|for \w+ in\b|while .+|if .+:|elif .+:|else:|def \w+|class \w+.*:|import \w+$|from \w+ import|\w+ ?= ?\S|@\w+|print\s+[\"'])", code)
                    and (re.search(r"[()=:\[\]{}\"']", code) or code.startswith("import"))) or "\n" in code and bool(re.search(r"^\s*(def|for|if|while|print|import)\b", code, re.M))
    if not tree.body:
        return False
    if any(not isinstance(node, ast.Expr) and not (isinstance(node, ast.AnnAssign) and not node.value) for node in tree.body):
        return True
    if isinstance(tree.body[0], ast.AnnAssign):
        return False
    value = tree.body[0].value
    if isinstance(value, ast.Name):
        return value.id in session and not value.id.startswith("__") or len(tree.body) > 1
    names = {node.id for node in ast.walk(value) if isinstance(node, ast.Name)}
    known = all(name in session or hasattr(builtins, name) for name in names)
    if isinstance(value, ast.Constant):
        return False
    return known or any(isinstance(node, (ast.Call, ast.ListComp, ast.Subscript, ast.JoinedStr)) for node in ast.walk(value))


def needs_more(code):
    """True if you're in the middle of typing a block, like after "for i in range(3):" """
    code = straighten(code)
    if not looks_like_code(code):
        return False
    problem = parse_error(code)
    return code.rstrip().endswith(":") or code.startswith("@") and "\n" not in code or bool(problem and "was never closed" in problem.msg and code.rstrip()[-1] in "([{,")

def read_block(first):
    """Keep asking for lines until the block is finished. He does the spaces for you."""
    lines = [straighten(first)]
    depth = 4 if lines[0].rstrip().endswith(":") else 0
    print("(keep going. an empty line steps back out, and one more finishes)")
    while True:
        line = straighten(input("... " + " " * depth))
        if "\n" in line:
            return "\n".join(lines + [line])
        if not line.strip():
            if depth == 0:
                return "\n".join(lines)
            depth -= 4
            continue
        if line.startswith(" "):
            depth = len(line) - len(line.lstrip())   # you did the spaces yourself
        elif re.match(r"(else|elif|except|finally)\b", line) and depth >= 4 and not lines[-1].rstrip().endswith(":"):
            depth -= 4
        lines.append(" " * depth + line.strip())
        if line.rstrip().endswith(":"):
            depth += 4


# ---------- Running code ----------

class StopProgram(BaseException):
    pass

class Output(io.TextIOBase):
    """Passes what a program prints to the screen, but not forever."""
    def __init__(self, screen):
        self.screen, self.printed = screen, 0

    def write(self, text):
        self.printed += len(text)
        if self.printed > MAX_OUTPUT:
            raise StopProgram("it printed too much, so i stopped it. is there a loop that never ends?")
        return self.screen.write(text)

    def flush(self):
        self.screen.flush()

def run(code, names=None, quiet=False):
    """Run code. Returns the error, or None if it worked."""
    names = session if names is None else names
    screen, real_input, real_sleep = sys.stdout, builtins.input, time.sleep
    deadline = [time.monotonic() + RUN_SECONDS]
    limit = [time.monotonic() + MOST_SECONDS]

    def watch(frame, event, arg):
        if frame.f_code.co_filename != FILE_NAME:
            return None
        now = time.monotonic()
        if now > deadline[0] or now > limit[0]:
            raise StopProgram(f"it ran for {RUN_SECONDS if now <= limit[0] else MOST_SECONDS} seconds without finishing, so i stopped it. is there a loop that never ends?")
        return watch

    def ask(prompt=""):
        print(prompt, end="", flush=True)
        line = real_input()
        if line.strip().lower() == "/stop":
            raise StopProgram("okay, stopped")
        deadline[0], limit[0] = time.monotonic() + RUN_SECONDS, time.monotonic() + MOST_SECONDS
        return line

    def sleep(seconds):
        real_sleep(min(seconds, 60))
        deadline[0] += seconds

    try:
        tree = ast.parse(code, FILE_NAME)
        ending = None
        if tree.body and isinstance(tree.body[-1], ast.Expr):
            ending = ast.Expression(tree.body.pop().value)  # show the last value, like the real Python prompt
        builtins.input, time.sleep = ask, sleep
        sys.stdout = output = Output(io.StringIO() if quiet else screen)
        sys.settrace(watch)
        exec(compile(tree, FILE_NAME, "exec"), names)
        if ending:
            value = eval(compile(ending, FILE_NAME, "eval"), names)
            if value is not None:
                print(repr(value))
        return None
    except SystemExit:
        return None
    except (Exception, StopProgram, KeyboardInterrupt, RecursionError) as error:
        return error
    finally:
        sys.settrace(None)
        last["printed"] = getattr(sys.stdout, "printed", 0)
        sys.stdout, builtins.input, time.sleep = screen, real_input, real_sleep

def run_and_explain(code, names=None):
    code = straighten(code)
    last["code"], last["fixed"] = code, ""
    error = run(code, names)
    if error is None:
        last["error"] = ""
        return ""
    if isinstance(error, StopProgram):
        return str(error)
    return explain_error(error, code)


# ---------- Errors: what they mean and how to fix them ----------

def error_line(error):
    if isinstance(error, SyntaxError):
        return error.lineno or 1
    numbers = [frame.lineno for frame in traceback.extract_tb(error.__traceback__) if frame.filename == FILE_NAME]
    return numbers[-1] if numbers else 1

def error_meaning(text):
    for pattern, about in errors:
        found = re.search(pattern, text)
        if found:
            for number, group in enumerate(found.groups(), 1):
                about = about.replace(f"${number}", group or "")
            return about
    return ""

def explain_error(error, code):
    lines = code.split("\n")
    number = min(error_line(error), len(lines))
    name = type(error).__name__
    message = error.msg if isinstance(error, SyntaxError) else str(error)
    last["error"] = f"{name}: {message}"
    parts = [f"{name} on line {number}: {message}", f"    {lines[number - 1].strip()}", ""]
    parts.append(error_meaning(f"{name}: {message}") or "Python got stuck on that line.")
    fixed = fix(code, error)
    if fixed and fixed != code:
        last["fixed"] = fixed
        parts.append('I think I can fix it. Say "fix it".')
    return "\n".join(parts)

def parse_error(code):
    try:
        compile(code, FILE_NAME, "exec")
    except SyntaxError as error:
        return error
    return None

useful_modules = "random math time datetime json re os sys string collections itertools statistics functools".split()

def fix(code, error=None):
    """Try small repairs until the code reads properly. Returns the new code, or "" if he can't."""
    start = code
    for _ in range(12):
        broken = parse_error(code)
        if not broken:
            break
        repaired = fix_syntax(code, broken)
        if not repaired or repaired == code:
            return ""
        code = repaired
    if parse_error(code):
        return ""
    if error is not None and not isinstance(error, SyntaxError):
        code = fix_running(code, error) or code
        if parse_error(code):
            return ""
    return code if code != start else ""

def fix_syntax(code, error):
    lines = code.split("\n")
    number = max(0, min((error.lineno or 1) - 1, len(lines) - 1))
    line, message = lines[number], error.msg
    space = line[:len(line) - len(line.lstrip())]

    def change(new, place=None):
        copy = list(lines)
        copy[number if place is None else place] = new
        return "\n".join(copy)

    # Habits from other languages
    swaps = [(r"\belse if\b", "elif"), (r"\belseif\b", "elif"), (r"&&", " and "), (r"\|\|", " or "), (r"(\w+)\+\+", r"\1 += 1"), (r"(\w+)--(?!\w)", r"\1 -= 1"),
             (r"^\s*function (\w+)", space + r"def \1"), (r"^\s*(?:var|let|const) (\w+)", space + r"\1"), (r"console\.log\(", "print("), (r"!(?=\w)", "not "), (r"\)\s*\{\s*$", "):"), (r"^\s*\}\s*$", "")]
    for pattern, new in swaps:
        changed = re.sub(pattern, new, line)
        if changed != line:
            return change(changed)

    if "Missing parentheses in call to" in message:
        found = re.match(r"(\s*)(print|exec)\s+(.*)", line)
        return change(f"{found[1]}{found[2]}({found[3]})") if found else ""
    if "expected ':'" in message or re.match(r"\s*(if|elif|else|for|while|def|class|try|except|finally|with)\b[^:]*$", line):
        body, comment = (re.split(r"\s+#", line, maxsplit=1) + [""])[:2]
        if not body.rstrip().endswith(":"):
            return change(body.rstrip() + ":" + ("  # " + comment.strip() if comment else ""))
    if "was never closed" in message:
        opened = message[message.index("'") + 1]
        return change(line.rstrip().rstrip(":") + {"(": ")", "[": "]", "{": "}"}[opened] + (":" if line.rstrip().endswith(":") else ""))
    if "unterminated" in message and "string" in message:
        at = (error.offset or 1) - 1
        quote = line[at] if at < len(line) and line[at] in "\"'" else next((letter for letter in line if letter in "\"'"), '"')
        ending = re.search(r"\)*:?\s*$", line)[0]
        return change(line[:len(line) - len(ending)] + quote + ending)
    if "expected an indented block" in message:
        above = next((place for place in range(number - 1, -1, -1) if lines[place].rstrip().endswith(":")), None)
        if above is None:
            return ""
        deep = len(lines[above]) - len(lines[above].lstrip()) + 4
        if not line.strip() or number == above:
            lines.insert(above + 1, " " * deep + "pass")
            return "\n".join(lines)
        return change(" " * deep + line.lstrip())
    if "unexpected indent" in message:
        above = next((lines[place] for place in range(number - 1, -1, -1) if lines[place].strip()), "")
        return change(above[:len(above) - len(above.lstrip())] + line.lstrip())
    if "unindent does not match" in message:
        depths = sorted({len(other) - len(other.lstrip()) for other in lines[:number] if other.strip()})
        return change(" " * min(depths, key=lambda depth: abs(depth - len(space))) + line.lstrip()) if depths else ""
    if "unmatched" in message:
        at = (error.offset or 1) - 1
        return change(line[:at] + line[at + 1:])
    if re.search(r"\b(if|elif|while)\b", line) and re.search(r"(?<![=!<>])=(?!=)", line):
        return change(re.sub(r"(?<![=!<>])=(?!=)", "==", line))
    if "forgot a comma" in message:
        found = re.sub(r"(\"[^\"]*\"|'[^']*'|\b\w+\b)(\s+)(?=[\"'\w])", r"\1,\2", line)
        return change(found)
    return ""

def fix_running(code, error):
    lines = code.split("\n")
    number = min(error_line(error), len(lines)) - 1
    line, message = lines[number], str(error)

    def change(new):
        copy = list(lines)
        copy[number] = new
        return "\n".join(copy)

    if isinstance(error, NameError):
        name = getattr(error, "name", None) or (re.search(r"'(\w+)'", message) or [""] * 2)[1]
        if name == "console":
            return code.replace("console.log(", "print(")
        if name in useful_modules:
            return f"import {name}\n" + code
        for module in useful_modules:
            if name and re.search(rf"\b{name}\(", line) and module in ("random", "math", "time") and hasattr(importlib.import_module(module), name):
                return f"from {module} import {name}\n" + code
        easy = {"true": "True", "false": "False", "null": "None", "none": "None", "Print": "print", "PRINT": "print", "Input": "input", "string": "str", "integer": "int", "lenght": "len", "length": "len"}
        used = {node.id for node in ast.walk(ast.parse(code)) if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store)}
        used |= {node.name for node in ast.walk(ast.parse(code)) if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        used |= {argument.arg for node in ast.walk(ast.parse(code)) if isinstance(node, ast.arguments) for argument in node.args}
        close = [easy[name]] if name in easy else difflib.get_close_matches(name, [other for other in list(used) + dir(builtins) if other != name], 1, 0.7)
        if close:
            return re.sub(rf"\b{re.escape(name)}\b", close[0], code)
        return change(re.sub(rf"\b{re.escape(name)}\b", f'"{name}"', line)) if re.fullmatch(rf"\s*print\({re.escape(name)}\)\s*", line) else ""

    # age + 1, where age came from input() and is still text
    from_input = [name for name in re.findall(r"(\w+)\s*=\s*input\(", code) if re.search(rf"\b{name}\b *[-+*/] *\d|\d *[-+*/] *{name}\b", line)]
    if isinstance(error, TypeError) and not from_input and ("concatenate str" in message or "unsupported operand type(s) for +" in message and "'str'" in message):
        class WrapNumbers(ast.NodeTransformer):
            def visit_BinOp(self, node):
                self.generic_visit(node)
                if isinstance(node.op, ast.Add):
                    texty = lambda side: isinstance(side, (ast.Constant, ast.JoinedStr)) and isinstance(getattr(side, "value", ""), str) or isinstance(side, ast.Call) and getattr(side.func, "id", "") == "str" or isinstance(side, ast.BinOp) and (texty(side.left) or texty(side.right))
                    wrap = lambda side: side if texty(side) else ast.Call(ast.Name("str", ast.Load()), [side], [])
                    if texty(node.left) or texty(node.right):
                        node.left, node.right = wrap(node.left), wrap(node.right)
                return node
        space = line[:len(line) - len(line.lstrip())]
        try:
            fixed = ast.unparse(WrapNumbers().visit(ast.parse(line.strip())))
            if fixed != ast.unparse(ast.parse(line.strip())):
                return change(space + fixed)
        except SyntaxError:
            pass
    if isinstance(error, TypeError) and ("'str'" in message or from_input):
        # Usually a number from input() that is still text
        changed = re.sub(r"(=\s*)input\(", r"\1int(input(", code)
        if changed != code:
            fixed = []
            for old, new in zip(code.split("\n"), changed.split("\n")):
                name = re.match(r"\s*(\w+)\s*=", old)
                same_line = old == new or name and name[1] not in line
                fixed.append(old if same_line else re.sub(r"(int\(input\((?:\"[^\"]*\"|'[^']*'|[^()]*)\))", r"\1)", new))
            return "\n".join(fixed)
    if isinstance(error, AttributeError):
        name = getattr(error, "name", "") or ""
        renamed = {"push": "append", "add": "append", "size": None, "length": None, "toUpperCase": "upper", "toLowerCase": "lower", "uppercase": "upper", "lowercase": "lower", "trim": "strip", "contains": "__contains__", "indexOf": "index"}
        if name in ("length", "size"):
            return change(re.sub(rf"(\w+)\.{name}(\(\))?", r"len(\1)", line))
        thing = getattr(error, "obj", None)
        new = renamed.get(name) if hasattr(thing, renamed.get(name) or "?") else (difflib.get_close_matches(name, [other for other in dir(thing) if not other.startswith("_")], 1, 0.6) or [None])[0]
        return change(re.sub(rf"\.{re.escape(name)}\b", "." + new, line)) if new else ""
    if isinstance(error, KeyError):
        changed = re.sub(r"(\w+)\[([^\[\]]+)\](?!\s*=[^=])", r'\1.get(\2, "not found")', line)
        return change(changed) if changed != line else ""
    if isinstance(error, ModuleNotFoundError):
        close = difflib.get_close_matches(error.name or "", useful_modules, 1, 0.7)
        return re.sub(rf"\b{re.escape(error.name)}\b", close[0], code) if close else ""
    return ""


# ---------- Explaining any code, piece by piece ----------

signs = {ast.Add: "plus", ast.Sub: "minus", ast.Mult: "times", ast.Div: "divided by", ast.Mod: "modulo (the remainder)", ast.Pow: "to the power of", ast.FloorDiv: "divided (rounded down) by",
         ast.Eq: "equals", ast.NotEq: "is not", ast.Gt: "is more than", ast.Lt: "is less than", ast.GtE: "is at least", ast.LtE: "is at most", ast.In: "is in", ast.NotIn: "is not in", ast.Is: "is", ast.IsNot: "is not"}

def say(node):
    """Say a piece of code in English."""
    code = ast.unparse(node)
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        if isinstance(node.left, ast.BinOp) and isinstance(node.left.op, ast.Mod) and isinstance(node.ops[0], ast.Eq) and ast.unparse(node.comparators[0]) == "0":
            return f"{say(node.left.left)} can be divided evenly by {say(node.left.right)}"
        return f"{say(node.left)} {signs[type(node.ops[0])]} {say(node.comparators[0])}"
    if isinstance(node, ast.BoolOp):
        return (" and " if isinstance(node.op, ast.And) else " or ").join(say(value) for value in node.values)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return f"not {say(node.operand)}"
    if isinstance(node, ast.BinOp) and len(code) < 40:
        return f"{say(node.left)} {signs.get(type(node.op), 'combined with')} {say(node.right)}"
    if isinstance(node, ast.List):
        return f"a list with {len(node.elts)} things" if node.elts else "an empty list"
    if isinstance(node, ast.Dict):
        return f"a dictionary with {len(node.keys)} entries" if node.keys else "an empty dictionary"
    if isinstance(node, (ast.ListComp, ast.GeneratorExp, ast.SetComp)):
        loop = node.generators[0]
        only = f", but only if {say(loop.ifs[0])}" if loop.ifs else ""
        return f"{say(node.elt)} for every {ast.unparse(loop.target)} in {say(loop.iter)}{only}"
    if isinstance(node, ast.IfExp):
        return f"{say(node.body)} if {say(node.test)}, otherwise {say(node.orelse)}"
    if isinstance(node, ast.JoinedStr):
        inside = [ast.unparse(part.value) for part in node.values if isinstance(part, ast.FormattedValue)]
        return "a message" + (f" with {', '.join(inside)} filled in" if inside else "")
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        text = " ".join(node.value.split("\n")).strip()
        return f'"{text}"' if len(text) < 40 else "some text"
    if isinstance(node, ast.Call):
        name, given = ast.unparse(node.func), [say(argument) for argument in node.args]
        first = given[0] if given else ""
        if name == "input":
            return f"what you type (after showing {first})" if first else "what you type"
        if name in ("int", "float", "str", "list", "bool"):
            return f"{first or 'nothing'} turned into {dict(int='a whole number', float='a decimal number', str='text', list='a list', bool='true or false')[name]}"
        if name == "len":
            return f"how long {first} is"
        if name == "range" and given:
            low, high = ("0", node.args[0]) if len(given) == 1 else (given[0], node.args[1])
            top = str(high.value - 1) if isinstance(high, ast.Constant) and isinstance(high.value, int) else f"just before {say(high)}"
            return f"the numbers {low} to {top}" + (f", counting by {given[2]}" if len(given) > 2 else "")
        if name in ("random.randint", "randint") and len(given) == 2:
            return f"a random number from {given[0]} to {given[1]}"
        if name in ("random.choice", "choice"):
            return f"a random pick from {first}"
        if name in ("sum", "max", "min", "sorted", "abs", "round", "reversed"):
            return {"sum": "the total of", "max": "the biggest of", "min": "the smallest of", "sorted": "a sorted copy of", "abs": "the size of", "round": "the rounded version of", "reversed": "the backwards version of"}[name] + " " + first
        return f"the result of {name}({', '.join(ast.unparse(argument) for argument in node.args)})"
    return code

def explain_step(node):
    """One sentence for one line of code."""
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        names = ", ".join(alias.name for alias in node.names)
        return f"brings in {names}" + (f" from {node.module}" if isinstance(node, ast.ImportFrom) else "") + ", so the code can use it"
    if isinstance(node, ast.Assign):
        return f"saves {say(node.value)} as {', '.join(ast.unparse(target) for target in node.targets)}"
    if isinstance(node, ast.AnnAssign):
        return f"saves {say(node.value) if node.value else 'nothing yet'} as {ast.unparse(node.target)}"
    if isinstance(node, ast.AugAssign):
        name, value = ast.unparse(node.target), say(node.value)
        return {ast.Add: f"adds {value} to {name}", ast.Sub: f"takes {value} away from {name}", ast.Mult: f"multiplies {name} by {value}", ast.Div: f"divides {name} by {value}"}.get(type(node.op), f"changes {name} using {value}")
    if isinstance(node, ast.FunctionDef):
        takes = ", ".join(argument.arg for argument in node.args.args if argument.arg != "self")
        return f"makes a function called {node.name}" + (f" that takes {takes}" if takes else "")
    if isinstance(node, ast.ClassDef):
        return f"makes a class (a blueprint) called {node.name}"
    if isinstance(node, ast.For):
        return f"goes through {say(node.iter)}, calling each one {ast.unparse(node.target)}, and does this:"
    if isinstance(node, ast.While):
        return "repeats this forever, until something stops it:" if ast.unparse(node.test) in ("True", "1") else f"repeats this as long as {say(node.test)}:"
    if isinstance(node, ast.If):
        return f"checks if {say(node.test)}. if so:"
    if isinstance(node, ast.Return):
        return f"gives back {say(node.value)}" if node.value else "stops the function"
    if isinstance(node, ast.Break):
        return "stops the loop"
    if isinstance(node, ast.Continue):
        return "skips to the next time around the loop"
    if isinstance(node, ast.Pass):
        return "does nothing"
    if isinstance(node, ast.Try):
        return "tries this, in case something goes wrong:"
    if isinstance(node, ast.With):
        return f"opens {ast.unparse(node.items[0].context_expr)} and closes it when done:"
    if isinstance(node, ast.Raise):
        return "makes an error on purpose"
    if isinstance(node, ast.Expr):
        value = node.value
        if isinstance(value, ast.Constant):
            return ""
        if isinstance(value, ast.Call):
            name, given = ast.unparse(value.func), [say(argument) for argument in value.args]
            if name == "print":
                return f"shows {' and '.join(given)} on the screen" if given else "shows an empty line"
            if name.endswith(".append") and given:
                return f"adds {given[0]} to the end of {name[:-7]}"
            if name in ("time.sleep", "sleep") and given:
                return f"waits {given[0]} seconds"
            return f"runs {name}" + (f" with {', '.join(given)}" if given else "")
        return f"works out {say(value)}"
    if isinstance(node, ast.Global):
        return f"uses the outside {', '.join(node.names)}"
    return f"does {ast.unparse(node).splitlines()[0]}"

def explain_code(code):
    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        return explain_error(error, code)
    lines = []

    def walk(body, depth):
        for node in body:
            step = explain_step(node)
            if step:
                lines.append(f"{'   ' * depth}line {node.lineno}: {step}")
            if isinstance(node, ast.If):
                walk(node.body, depth + 1)
                rest = node.orelse
                if rest and not (len(rest) == 1 and isinstance(rest[0], ast.If)):
                    lines.append(f"{'   ' * depth}otherwise:")
                    walk(rest, depth + 1)
                else:
                    walk(rest, depth)
                continue
            for part in ("body", "orelse", "finalbody"):
                if part in node._fields and isinstance(getattr(node, part), list):
                    walk(getattr(node, part), depth + 1)
                if part == "body":
                    for handler in getattr(node, "handlers", []):
                        lines.append(f"{'   ' * depth}if there's {'a ' + ast.unparse(handler.type) if handler.type else 'any error'}:")
                        walk(handler.body, depth + 1)
    walk(tree.body, 0)
    if len(lines) > 45:
        lines = lines[:45] + [f"...and {len(lines) - 45} more steps like that"]
    return "\n".join(lines) or "there's nothing in there that does anything"

def rename(code, old, new):
    """Rename something everywhere, but leave the text in quotes alone."""
    if sys.version_info < (3, 12) or parse_error(code):
        return re.sub(rf"\b{old}\b", new, code)
    lines = code.split("\n")
    for token in reversed(list(tokenize.generate_tokens(io.StringIO(code).readline))):
        if token.type == tokenize.NAME and token.string == old:
            row, column = token.start
            lines[row - 1] = lines[row - 1][:column] + new + lines[row - 1][column + len(old):]
    return "\n".join(lines)

def add_comments(code):
    lines, notes = code.split("\n"), {}
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.stmt) and node.lineno not in notes:
            step = explain_step(node).rstrip(":")
            if step and "#" not in lines[node.lineno - 1]:
                notes[node.lineno] = step
    result = []
    for number, line in enumerate(lines, 1):
        if number in notes:
            result.append(line[:len(line) - len(line.lstrip())] + "# " + notes[number])
        result.append(line)
    return "\n".join(result)


# ---------- What every Python function does, from Python's own notes ----------

doc_types = {"text": str, "string": str, "str": str, "list": list, "dictionary": dict, "dict": dict, "set": set, "tuple": tuple, "int": int, "float": float}

def find_thing(name):
    name = name.strip("` ().'\"").replace("()", "")
    if not re.fullmatch(r"[A-Za-z_][\w.]*", name) or name.startswith("_") or "__" in name:
        return None
    start, _, rest = name.partition(".")
    if rest:
        home = doc_types.get(start.lower())
        if home is None and start in useful_modules + ["csv", "pathlib", "decimal", "fractions", "textwrap", "copy", "heapq", "bisect", "secrets", "hashlib", "calendar", "uuid", "enum", "dataclasses", "typing", "operator"]:
            home = importlib.import_module(start)
        thing = home
        for part in rest.split("."):
            thing = getattr(thing, part, None)
        return (name, thing) if thing is not None else None
    if hasattr(builtins, name):
        return name, getattr(builtins, name)
    for title, home in (("str", str), ("list", list), ("dict", dict), ("set", set)):
        if hasattr(home, name):
            return f"{title}.{name}", getattr(home, name)
    for module in ("random", "math", "time", "json", "statistics", "itertools", "collections", "functools", "string", "re", "datetime"):
        found = getattr(importlib.import_module(module), name, None)
        if found is not None and not inspect.ismodule(found):
            return f"{module}.{name}", found
    return None

def load_reference():
    if reference:
        return
    try:
        with open(REFERENCE_FILE, encoding="utf-8") as file:
            for line in file:
                if not line.startswith("#"):
                    name, how, about = line.rstrip("\n").split("|", 2)
                    reference[name] = (how, about)
    except OSError:
        pass

def in_reference(name):
    """Find split, str.split, random.choice or datetime.now in Python's notes."""
    load_reference()
    name = re.sub(r"\(.*", "", name.strip("` '\"")).strip(".")
    name = re.sub(r"^(string|text)\.", "str.", re.sub(r"^dictionary\.", "dict.", name, flags=re.I), flags=re.I)
    if name in reference:
        return name
    short = {}
    for full in reference:
        if full.lower() == name.lower() or full.lower().endswith("." + name.lower()):
            short[full] = True
    homes = ["str", "list", "dict", "set", "random", "math", "time", "datetime", "json", "os", "pathlib", "collections", "itertools", "functools", "re", "statistics", "file"]
    return min(short, key=lambda full: (homes.index(full.split(".")[0]) if full.split(".")[0] in homes else 99, full.count("."), len(full)), default="")

def list_module(name):
    """Everything in a module or a type, like random or str."""
    load_reference()
    name = {"string": "str", "strings": "str", "text": "str", "lists": "list", "dictionary": "dict", "dictionaries": "dict", "sets": "set", "tuples": "tuple", "files": "file"}.get(name, name)
    inside = [full[len(name) + 1:] for full in reference if full.startswith(name + ".") and "." not in full[len(name) + 1:]]
    if not inside:
        return ""
    about = reference.get("*" + name, ("", ""))[1]
    more = f"\n...and {len(inside) - 90} more" if len(inside) > 90 else ""
    return f"{name}: {about}\n\n" .replace(": \n", ":\n") + ", ".join(inside[:90]) + more + f'\n\nAsk about any of them, like "what does {name}.{inside[0]} do".'

common = "str list dict set random math time datetime json os pathlib collections itertools functools re statistics file shutil csv string calendar textwrap copy secrets heapq".split()

def search_reference(request):
    """Look through all of Python for something that does what you asked."""
    load_reference()
    asked = [stem(word) for word in key_words(request) if word not in ("function", "method", "module", "way", "find", "finds", "get", "gets", "gives", "work", "works")]
    if not asked:
        return []
    found = []
    for full, (how, about) in reference.items():
        if full.startswith("*"):
            continue
        text = {stem(word) for word in re.findall(r"[a-z]+", (re.sub(r"[._]", " ", full) + " " + about).lower())}
        shared = sum(word in text for word in asked)
        if shared >= max(1, len(asked) * 0.75):
            home = full.split(".")[0]
            found.append((-shared, home not in common and "." in full, stem(full.split(".")[-1].lower()) not in asked, len(about), full))
    return [item[-1] for item in sorted(found)[:5]]

def python_notes(name):
    known = in_reference(name)
    if known:
        how, about = reference[known]
        return f"{known}{how}\n\n{about}"
    found = find_thing(name)
    if not found:
        return ""
    title, thing = found
    about = (inspect.getdoc(thing) or "").strip()
    if not callable(thing):
        return f"{title} is {thing!r}"[:300]
    try:
        how = title + str(inspect.signature(thing)).replace("self, /, ", "").replace("self, ", "").replace("(self, /)", "()").replace("(self)", "()").replace(", /", "").replace("(/)", "()")
    except (ValueError, TypeError):
        how = title + "(...)"
    about = re.sub(rf"^{re.escape(title.split('.')[-1])}\(.*?\)( -> .+?)?\n+", "", about)
    first = about.split("\n\n")[0].replace("\n", " ")
    return f"{how}\n\n{first[:400] or 'Python has no notes on that one.'}"


# ---------- Writing code ----------

def numbers_in(text):
    return [int(float(number)) if float(number) == int(float(number)) else float(number) for number in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w.]*\w)", text)]

def fill_in(program, request):
    """Put your numbers and names into a program's <<name:default>> spots."""
    spots = list(dict.fromkeys(re.findall(r"<<(\w+):(.*?)>>", program["code"])))
    numbers = numbers_in(request)
    number_spots = [name for name, default in spots if re.fullmatch(r"-?\d+(\.\d+)?", default)]
    values = dict(spots)
    if len(numbers) == 1 and "high" in number_spots:
        values["high"] = numbers[0]
    else:
        values.update(zip(number_spots, numbers))
    if "low" in values and "high" in values and float(values["low"]) > float(values["high"]):
        values["low"], values["high"] = values["high"], values["low"]
    named = re.search(r"\b(?:called|named|for|about|says|saying) [\"']?([A-Za-z][\w ]*?)[\"']?(?= with | from | that | and | in |$)", request)
    for name, default in spots:
        if name not in number_spots and named and not set(key_words(named[1])) & set(program["words"]):
            values[name] = named[1]
    return re.sub(r"<<(\w+):.*?>>", lambda spot: str(values[spot[1]]), program["code"])

def find_page(request):
    """A whole web page he knows, like a snake game."""
    asked = set(key_words(re.sub(r"\b(html5?|css|web ?sites?|web ?pages?|page|site|javascript|js|canvas|browser|tag)\b", " ", request)))
    best, points = None, 0
    for page in web.pages:
        name = set(key_words(page["name"]))
        known = name | {word for typed in page["words"] for word in key_words(typed)}
        score = len(asked & known) / len(asked) + len(asked & name) / len(name) if asked else 0
        if score > points and asked & name - {"game"} and len(asked - known) <= len(asked) / 3:
            best, points = page, score
    return best

def find_program(request):
    asked = key_words(request)
    if not asked or not programs:
        return None, []
    counts = {}
    for program in programs:
        for word in set(program["words"]):
            counts[word] = counts.get(word, 0) + 1
    known = [word if word in counts else (difflib.get_close_matches(word, counts, 1, 0.84) or [word])[0] if len(word) > 4 else word for word in asked]
    weight = lambda word: 1 / counts.get(word, 1) ** 0.5
    scored = []
    for program in programs:
        name = set(key_words(program["name"]))
        shared = set(known) & set(program["words"])
        cover = sum(weight(word) for word in shared) / sum(weight(word) if word in counts else 0.7 for word in set(known))
        full = len(name & set(known)) / max(1, len(name))
        scored.append((cover + full * 0.6, cover, program))
    scored.sort(key=lambda item: -item[0])
    best = scored[0]
    return (best[2] if best[1] >= 0.6 or best[0] >= 1.0 and best[1] >= 0.45 else None), [item[2] for item in scored[:3] if item[1] > 0]

number_filters = [
    (r"\beven\b", "n % 2 == 0", "even"), (r"\bodd\b", "n % 2 == 1", "odd"), (r"\bprimes?\b", "is_prime(n)", "prime"),
    (r"(?:divisible by|multiples? of|divides? by) (\d+)", "n % $1 == 0", "divisible by $1"),
    (r"(?:greater|bigger|more|higher|larger) than (\d+)|over (\d+)|above (\d+)", "n > $1", "over $1"), (r"(?:less|smaller|lower) than (\d+)|below (\d+)|under (\d+)", "n < $1", "under $1"),
    (r"\bperfect squares?\b", "int(n ** 0.5) ** 2 == n", "perfect square"),
]
number_changes = [(r"\bsquare[sd]?\b(?! root)", "n ** 2", "squared"), (r"\bcube[sd]?\b", "n ** 3", "cubed"), (r"\bdoubled?\b", "n * 2", "doubled"), (r"\btripled?\b", "n * 3", "tripled"), (r"\bhalved?\b|\bhalf\b", "n / 2", "halved"),
                  (r"(?:times|multiplied by) (\d+)", "n * $1", "times $1"), (r"square roots?", "round(n ** 0.5, 2)", "square rooted")]
number_endings = [(r"\b(sum|total|add up|adds up|added)\b", "sum(numbers)", "total"), (r"\baverage\b|\bmean\b", "sum(numbers) / len(numbers)", "average"), (r"\bcount\b(?! (?:to|from|up|down))|\bhow many\b", "len(numbers)", "count"),
                  (r"\b(biggest|largest|highest|max|maximum)\b", "max(numbers)", "biggest"), (r"\b(smallest|lowest|min|minimum)\b", "min(numbers)", "smallest"), (r"\bproduct\b|multiply (?:all|them)", "math.prod(numbers)", "product"),
                  (r"\b(reverse|reversed|backwards|descending)\b", "numbers[::-1]", "backwards"), (r"\bsort(?:ed)?\b", "sorted(numbers)", "sorted")]

def number_program(request):
    """Build code like "the sum of the squares of the odd numbers from 1 to 20" from parts."""
    text = request.lower()
    found = re.search(r"(?:from |between )?(-?\d+) ?(?:to|and|through|-|until) ?(-?\d+)", text)
    given = re.search(r"(-?\d+(?:\.\d+)?(?:\s*(?:,|and)\s*-?\d+(?:\.\d+)?){2,})", text)
    top = re.search(r"\b(?:up to|to|first|until) (\d+)", text)
    if given:
        source = "[" + ", ".join(re.findall(r"-?\d+(?:\.\d+)?", given[1])) + "]"
        rest = text.replace(given[1], " ")
    elif found:
        low, high = sorted((int(found[1]), int(found[2])))
        source = f"range({low}, {high + 1})"
        rest = text.replace(found[0], " ")
    elif top and re.search(r"\bnumbers?\b|\bprimes?\b|\bcount\b", text):
        source = f"range(1, {int(top[1]) + 1})"
        rest = text.replace(top[0], " ")
    else:
        return None

    def pick(options):
        for pattern, code, name in options:
            hit = re.search(pattern, rest)
            if hit:
                value = next((group for group in hit.groups() if group), "") if hit.groups() else ""
                yield code.replace("$1", value), name.replace("$1", value)
    keeps, changes, ending = list(pick(number_filters)), list(pick(number_changes))[:1], [] if re.search(r"\bcount (to|from|up)\b", text) else list(pick(number_endings))[:1]
    if re.search(r"\b(game|guess\w*|quiz|dice|random|fibonacci|factorial|rows?|stars?|days?|table|fizz\w*|password|timer|pick\w*|roman|binary|loop)\b", text):
        return None
    if not (keeps or changes or ending or re.search(r"\b(count|numbers?)\b", text)):
        return None

    if not (keeps or changes or ending or given):
        return f"for number in {source}:\n    print(number)"
    lines = []
    if ending and "math." in ending[0][0]:
        lines += ["import math", ""]
    if any("is_prime" in code for code, name in keeps):
        lines += ["def is_prime(n):", "    if n < 2:", "        return False", "    for divisor in range(2, int(n ** 0.5) + 1):", "        if n % divisor == 0:", "            return False", "    return True", ""]
    change = changes[0][0] if changes else "n"
    if keeps or changes:
        test = f" if {' and '.join(code for code, name in keeps)}" if keeps else ""
        lines.append(f"numbers = [{change} for n in {source}{test}]")
    else:
        lines.append(f"numbers = {source if given else f'list({source})'}")
    if ending:
        lines.append(f"print({ending[0][0]})")
    elif re.search(r"\b(each|every line|one per line|loop)\b", text):
        lines += ["for number in numbers:", "    print(number)"]
    else:
        lines.append("print(numbers)")
    return "\n".join(lines)

math_words = {"plus": "+", "added to": "+", "minus": "-", "times": "*", "multiplied by": "*", "divided by": "/", "to the power of": "**"}
compare_words = [("is greater than or equal to", ">="), ("is less than or equal to", "<="), ("is at least", ">="), ("is at most", "<="), ("is greater than", ">"), ("is bigger than", ">"), ("is more than", ">"), ("is over", ">"), ("is less than", "<"),
                 ("is smaller than", "<"), ("is under", "<"), ("is not equal to", "!="), ("is equal to", "=="), ("equals", "=="), ("is not", "!="), ("is in", "in"), ("is", "==")]

def value_code(text, names):
    """Turn "x plus 5" or "hello there" into Python."""
    text = text.strip().strip(".")
    for english, sign in math_words.items():
        text = re.sub(rf"\b{english}\b", sign, text)
    pieces = re.findall(r"\"[^\"]*\"|'[^']*'|[A-Za-z_]\w*|\d+(?:\.\d+)?|\*\*|[-+*/%()]", text)
    if pieces and all(re.fullmatch(r"\d+(\.\d+)?|\*\*|[-+*/%()]|[\"'].*", piece) or piece in names or piece in ("True", "False") for piece in pieces):
        try:
            ast.parse(text, mode="eval")
            return text
        except SyntaxError:
            pass
    return repr(text.strip("\"'"))

def translate(request):
    """Turn simple English steps into code: "set x to 5 then if x is over 3 print big"."""
    names, lines = set(), []
    steps = re.split(r"\s*(?:,? then |; |\n|\. (?=\w))\s*", re.sub(r"^(?:write |make |code )?(?:a program that |code that |something that )?", "", request.strip(), flags=re.I))

    def step_code(step, depth):
        step, space = step.strip().rstrip("."), "    " * depth
        found = re.fullmatch(r"(?:set|make|let) (\w+) (?:to|be|equal to|equal|=) (.+)", step, re.I) or re.fullmatch(r"(\w+) (?:is|=) (\d.*)", step, re.I)
        if found:
            value = value_code(found[2], names)
            names.add(found[1])
            return [f"{space}{found[1]} = {value}"]
        found = re.fullmatch(r"ask (?:me |the user |them )?(?:for )?(?:my |their |a |an |the )?(.+?)(?: and (?:save|store) it as (\w+))?", step, re.I)
        if found:
            name = found[2] or re.sub(r"\W+", "_", found[1].lower())
            names.add(name)
            question = f'input("What is your {found[1]}? ")'
            return [f"{space}{name} = " + (f"int({question})" if re.search(r"\b(age|number|score|year|amount|price)\b", found[1]) else question)]
        found = re.fullmatch(r"(?:print|say|show|display|prints|says|shows) (.+?) (\d+) times", step, re.I) or None
        if found:
            return [f"{space}for i in range({found[2]}):", f"{space}    print({value_code(found[1], names)})"]
        found = re.fullmatch(r"(?:repeat|do|loop)(?: this)? (\d+) times:? (.+)|(\d+) times:? (.+)", step, re.I)
        if found:
            count, inside = (found[1], found[2]) if found[1] else (found[3], found[4])
            body = step_code(inside, depth + 1)
            return [f"{space}for i in range({count}):"] + body if body else None
        found = re.fullmatch(r"if (.+?)(?:,| then)? ((?:print|say|show|set|add|repeat|ask|subtract).+?)(?:,? (?:otherwise|else) (.+))?", step, re.I)
        if found:
            test = found[1]
            for english, sign in compare_words:
                if f" {english} " in test:
                    left, right = test.split(f" {english} ", 1)
                    test = f"{value_code(left, names)} {sign} {value_code(right, names)}"
                    break
            else:
                return None
            body = step_code(found[2], depth + 1)
            other = step_code(found[3], depth + 1) if found[3] else []
            return None if body is None or other is None else [f"{space}if {test}:"] + body + ([f"{space}else:"] + other if other else [])
        found = re.fullmatch(r"add (.+) to (\w+)", step, re.I)
        if found:
            return [f"{space}{found[2]} += {value_code(found[1], names)}"]
        found = re.fullmatch(r"(?:subtract|take) (.+) from (\w+)", step, re.I)
        if found:
            return [f"{space}{found[2]} -= {value_code(found[1], names)}"]
        found = re.fullmatch(r"wait (\d+(?:\.\d+)?) seconds?", step, re.I)
        if found:
            return [f"{space}time.sleep({found[1]})"]
        found = re.fullmatch(r"(?:print|say|show|display|prints|says) (.+)", step, re.I)
        if found:
            pieces = [value_code(piece, names) for piece in re.split(r" and (?=\w+$)", found[1])] if any(re.search(rf"\b{name}\b", found[1]) for name in names) else [value_code(found[1], names)]
            return [f"{space}print({', '.join(pieces)})"]
        return None

    for step in filter(None, steps):
        code = step_code(re.sub(r"^and ", "", step), 0)
        if code is None:
            return None
        lines += code
    if any("time.sleep" in line for line in lines):
        lines = ["import time", ""] + lines
    return "\n".join(lines) or None

def class_program(request):
    found = re.search(r"\bclass (?:called |named |for (?:a |an )?)?[\"']?(\w+)[\"']?(?:.*?\b(?:with|that has|has)\b (.+))?", request, re.I)
    if not found or found[1].lower() in ("with", "that", "in", "work", "do", "is"):
        return None
    name = found[1][0].upper() + found[1][1:]
    fields = [re.sub(r"\W+", "_", re.sub(r"^(?:a|an|the|and) ", "", field.strip().lower())).strip("_") for field in re.split(r",| and ", found[2] or "name") if field.strip()]
    fields = [field for field in fields if field and not keyword.iskeyword(field)][:8] or ["name"]
    numbers = {"age", "score", "health", "speed", "price", "level", "year", "size", "goals", "points", "number", "damage", "height", "weight", "balance"}
    lines = [f"class {name}:", f"    def __init__(self, {', '.join(fields)}):"] + [f"        self.{field} = {field}" for field in fields]
    lines += ["", "    def describe(self):", "        return f\"" + f"{name}: " + ", ".join(f"{field} is {{self.{field}}}" for field in fields) + "\"", ""]
    samples = ", ".join("10" if field in numbers else f'"{ {"name": "Max", "color": "blue", "team": "PSG", "breed": "husky"}.get(field, "something") }"' for field in fields)
    lower = name.lower() if name.lower() != name else name + "1"
    return "\n".join(lines + [f"{lower} = {name}({samples})", f"print({lower}.describe())"])

def function_program(request):
    """ "a function called area that takes width and height and returns width times height" """
    found = re.search(r"function (?:called |named )(\w+)(?:.*?\b(?:takes?|with|given|using)\b (.+?))?(?:,? (?:and |that )*(returns?|prints?|gives back) (.+))?$", request, re.I)
    if not found:
        found = re.search(r"(?:function|program|code|script|something) (?:that |to |which |for )(add|subtract|multipl|divide)\w* (?:two |2 )?numbers", request, re.I)
        if not found:
            return None
        name, sign = {"add": ("add", "+"), "subtract": ("subtract", "-"), "multipl": ("multiply", "*"), "divide": ("divide", "/")}[found[1].lower()]
        return f"def {name}(a, b):\n    return a {sign} b\n\nprint({name}(6, 3))"
    inputs = [word for word in re.findall(r"[A-Za-z_]\w*", re.sub(r"\b(?:inputs?|arguments?|parameters?|numbers?|called|and|two|three|a list)\b(?=.*\w)", " ", found[2] or "")) if not keyword.iskeyword(word)][:6]
    inputs = list(dict.fromkeys(inputs)) or (["a", "b"] if re.search(r"two numbers", request) else [])
    if not found[4]:
        body = "    pass  # your code goes here"
    else:
        value = value_code(found[4], set(inputs))
        body = f"    {'print(' + value + ')' if found[3].lower().startswith('print') else 'return ' + value}"
    call = f"{found[1]}({', '.join(str(number) for number in range(2, 2 + len(inputs)))})"
    ending = call if (found[3] or "").lower().startswith("print") or not found[4] else f"print({call})"
    return f"def {found[1]}({', '.join(inputs)}):\n{body}\n\n{ending}"

def write_code(request):
    """Try every way he knows to write what you asked for. Returns (code, program, what it is)."""
    clean = straighten(request).strip().rstrip("?!. ")
    for maker, about in ((function_program, "Here's your function"), (class_program, "Here's your class")):
        code = maker(clean)
        if code and not parse_error(code):
            return code, None, about
    program, close = find_program(clean)
    exact = program and set(key_words(program["name"])) <= set(key_words(clean))
    if exact:
        return fill_in(program, clean), program, program["about"]
    if not re.search(r"\b(then|if|ask|set)\b", clean, re.I):
        code = number_program(clean)
        if code:
            return code, None, "Here you go, built from scratch"
    for maker, about in ((translate, "Here's that in Python"), (number_program, "Here you go, built from scratch")):
        code = maker(clean)
        if code and not parse_error(code):
            return code, None, about
    if program:
        return fill_in(program, clean), program, program["about"]
    return None, close, ""


# ---------- Lessons, other languages and challenges ----------

def find_lesson(text):
    text = " " + re.sub(r"[^a-z0-9 ]", " ", text.lower()) + " "
    best, points = None, 0
    for lesson in lessons:
        for word in lesson["words"]:
            if re.search(rf"\b{re.escape(word)}(?:s|es)?\b", text) and len(word) > points:
                best, points = lesson, len(word)
    return best

def other_language(text):
    lower = text.lower()
    names = {"js": "javascript", "node": "javascript", "cpp": "c++", "csharp": "c#", "golang": "go"}
    found = re.search(r"\b(?:in|to|using|with) (javascript|js|java|c\+\+|cpp|c#|csharp|html|ruby|go|golang|rust|swift|kotlin|sql|typescript|lua|php|bash)(?![\w+#])", lower) or re.search(r"^(javascript|java|c\+\+|c#|html|ruby|rust|swift|kotlin|sql|typescript|lua|php|bash) (.+)", lower)
    if not found:
        return ""
    language = languages.get(names.get(found[1], found[1]))
    if not language:
        return f"I don't know {found[1]} yet. I know {', '.join(item['title'] for item in languages.values())}, and Python best of all."
    topics = {"hello": "hello world", "print": "hello world", "variable": "variable", "if": "if", "else": "if", "for": "loop", "loop": "loop", "while": "loop", "function": "function", "method": "function",
              "list": "list", "array": "list", "input": "input", "class": "class", "select": "list", "button": "button", "page": "page", "website": "page", "image": "image", "link": "link", "table": "list"}
    rest = lower.replace(found[1], " ")
    for word in re.findall(r"[a-z]+", rest):
        topic = topics.get(word.rstrip("s") if word.rstrip("s") in topics else word)
        if topic in language["code"]:
            note(f"remembering {language['title']}")
            return f"Here's a {topic} in {language['title']} (I can only run Python, so try this one somewhere else):\n\n{language['code'][topic]}"
    note(f"remembering {language['title']}")
    return f"In {language['title']} I can show you: {', '.join(language['code'])}. Ask me like \"{list(language['code'])[0]} in {language['title'].lower()}\"."

def new_challenge(done):
    if not challenges:
        return "My challenges didn't load. Refresh the page and try again."
    options = [challenge for challenge in challenges if challenge["name"] not in done] or challenges
    level = min(len(options) - 1, 3)
    choice = options[int(time.time()) % (level + 1)]
    last["challenge"] = choice
    first = choice["tests"][0]
    return (f"Challenge: {choice['name']}\n\n{choice['task']}\n\nExample: {first.split(' == ')[0]} should give {first.split(' == ')[1]}\n\n"
            f"Write a function called {choice['function']}, then say \"check it\". You can say \"hint\" or \"solution\" too.")

def check_challenge(done):
    choice = last["challenge"]
    if not choice:
        return 'You\'re not doing a challenge right now. Say "challenge" to get one.'
    if not callable(session.get(choice["function"])):
        return f"I don't see a function called {choice['function']} yet. Write it first, then say \"check it\"."
    note("testing your function")
    for test in choice["tests"]:
        call, wanted = test.split(" == ")
        names = dict(session)
        error = run(f"_answer = {call}", names, quiet=True)
        if error:
            return f"Not yet. {call} crashed: {type(error).__name__}: {error}"
        if names["_answer"] != ast.literal_eval(wanted):
            return f"Close! {call} gave {names['_answer']!r}, but it should be {wanted}."
    last["challenge"] = None
    done.append(choice["name"])
    return f"You got it! All {len(choice['tests'])} tests passed. That's {len(set(done))} of {len(challenges)} challenges done. Say \"challenge\" for another one."


# ---------- Putting it together ----------

def show(code, about="", tip='Say "run it" to try it, or "explain it".'):
    last["code"], last["fixed"] = code, ""
    return "\n\n".join(filter(None, [about, code, tip]))

def tidy(text):
    return re.sub(r"^(hey |hi |ok |okay |so |please |jarvis |codex |now |can you |could you |will you |pls )+", "", text.strip().lower()).strip(" .!?")

make_words = r"(make|write|code|create|build|generate|program|give me|show me|i want|i need|let'?s make|do)"

def what_he_knows():
    names = ", ".join(program["name"] for program in programs)
    return (f"I can write these, and lots more like them:\n\n{names}\n\nI can also build things from a description, like \"the sum of the even numbers from 1 to 50\", "
            "\"a class called Player with name and goals\" or \"ask for my age then if age is over 12 print teenager\".\n\n"
            f"I make web pages too: {', '.join(page['name'] for page in web.pages)}, or any website you describe, like \"make a website about soccer with a list, a photo and a form, black background\".\n\n"
            f"And I know {len(recipes)} ways to do things in Python, plus every function that comes with it. Just ask \"how do i\" anything.")

code_words = re.compile(r"\b(python|code|coding|coder|codes|program|programs|programming|html5?|css|javascript|js|java|website|websites|web ?pages?|web ?sites?|script|function|functions|variable|variables|algorithm|debug|syntax|api|sql|json|"
                        r"dictionary in|for loop|while loop|loops?|if statement|recursion|decorator|lambda|tuple|boolean|regex|sqlite|pygame|tkinter|numpy|pandas|github|compiler|navbar|div tag|module|import|print statement|indentation|chatbot)\b")
make_verbs = re.compile(r"^(?:(?:can|could|will) (?:you|u) |please |pls |i want (?:you )?to |i wanna |let'?s |lets |help me )*(?:make|build|code|write|create|generate|program|design|convert|calculate|solve|simulate)\b(?: me\b)?")
not_code = re.compile(r"\b(sense|friends?|money|poem|song|story|joke|essay|letter|cake|food|dinner|lunch|breakfast|me (?:laugh|smile|happy|sad|feel)|it up|fun of|up my|bed|decision|sure|myself|a deal|a wish|a difference|rap|sentence|paragraph)\b")
also_words = set("class list string set object memory cloud cookie cookies bug bugs server branch shell library package file date print client commit merge deploy cache hash hosting java python frame table form button link image video dictionary dict return break continue pass time none nothing random math next input files sort test testing error errors scope range match map filter client binary bit bits ram cpu gpu ai url".split())

tidy_words = set("element elements event events selector tag tags html placeholder required disabled attribute attributes".split()) | also_words

def telling(text):
    """True if you're telling him about your own coding, like "yeah im gonna code", instead of asking him to do it."""
    simple = re.sub(r"^((yeah|yes|yep|yup|nah|no|ok|okay|well|so|um|oh|bro|hey|yo|i think|actually|and|but)\b,? ?)+", "", tidy(text))
    if re.search(r"\?|\b(you|u|help|how|show me|teach)\b", simple):
        return False
    if re.match(r"(i want|i need|i'?d like|i wanna have|give me|get me) (a|an|some)\b", simple):
        return False
    return bool(re.match(r"(i|i'?m|ive|i've|ill|i'll|we|we're|my|just|gonna|finna|probably|maybe|been|about to|thinking)\b", simple))

def about_code(text, answering=""):
    """Is this message about code? answering is what he just asked you while chatting, if he did."""
    answering = bool(re.search(r"\b(game|games|play|playing|into|for fun|hobby|favorite|up to)\b", answering))   # then "chess" is an answer
    typed, simple = straighten(text), tidy(text)
    since, active = last.get("since", 9), bool(last["code"])
    if re.fullmatch(r"(?:what is |what'?s |whats |solve |calculate |how much is )?[-\d.,+*/x()%^ ]+(?:(?:plus|minus|times|divided by) [\d.]+)?", simple):
        return since <= 2 and active and simple[-1:] != "="   # plain math has its own skill
    if looks_like_code(typed) or web.looks_like_html(typed) or web.looks_like_css(typed) or "\n" in typed and any(looks_like_code(line) or web.looks_like_html(line) for line in typed.split("\n")):
        return True
    if re.search(r"\b[A-Z]\w*(Error|Exception)\b", text) or re.search(r"</?[a-z]\w*[^>]*>", text):
        return True
    if telling(text) and not (since <= 3 and active):
        return bool(re.match(r"(yeah |ok |so |well )*(i'?m |i am |i want to |i wanna )?(gonna |going to |about to )?(make|makes?|making|build|building|code|coding) (a |an )?(new )?(game|website|web page)$|(yeah )?i (want to|wanna) (code|program)$", simple))
    if active and re.fullmatch(r"(run|test|try|start|play|fix|repair|explain|show|execute|save|preview|describe)( me)?( it| this| that| the (code|page|site|website|program)| my (code|page|site|website))?( again| as .+| called .+)?|what does (it|this|that|line \d+) do|explain line \d+|(add|put) (some )?comments?.*|comment it|how does (it|this|that) work", simple):
        return True
    if active and since <= 3 and re.match(r"(now |also |ok |and )*(make (the|it|its|my|all)|change|set|add|put|remove|delete|rename|call it|turn|use|give it|take out|insert)\b", simple):
        return True
    if since <= 2 and (last.get("asked") or last.get("choosing")) and len(simple.split()) < 7:
        return True
    if last["challenge"] and re.fullmatch(r"(give me )?(a )?(hint|help|solution|answer|the answer)|i give up|check( it| my code| this)?|did i get it.*|is (it|this|that) right", simple):
        return True
    if re.fullmatch(r"(give me |start )?(a |an |another |new |next )?(coding )?challenge( me)?|what (can|do) you (make|build|code)|(my|saved) (codes?|programs?)|open .+", simple) and (not simple.startswith("open") or active or since < 9):
        return True
    if vague_answer(simple).startswith(("What kind", "What should", "What's it", "Nice, let", "Sure. What")) and not answering and not re.search(r"\bplay\b|^(choose|pick|random|give|name|tell|list|okay|stuff$|things?$|something$)", simple) or simple in ("coding", "programming", "code"):
        return True
    if re.match(r"(do you|are you|can you (?:code|program)$|is |i'?m |i am |i |my |would you|he |she |you |we |a |that |just |even |nope|as |wow|get )", simple) and not re.search(r"\b(make|build|write|error|work|working|fix|how|want|need)\b", simple):
        return False
    if code_words.search(simple):
        return True
    if not_code.search(simple) and not re.search(r"\b(generator|calculator|checker|counter|converter)\b", simple):
        return False
    if make_verbs.match(simple):
        rest = make_verbs.sub("", simple).strip()
        return bool(find_program(rest)[0] or vague_answer(simple) or number_program(simple) or function_program(simple) or re.search(r"\b(game|app|site|page|tool|bot|clone|generator|calculator|checker|converter|quiz|timer|simulator)\b", rest))
    found = re.match(r"(?:how (?:do|can|would) (?:i|you)|how to)\b(.+)", simple)
    if found:
        if not_code.search(simple):
            return False
        return bool(re.search(r"\b(strings?|lists?|dictionar\w+|files?|int|integer|letters? appear\w*|palindrome|async|canvas|new tab|remove spaces|decimals?|uppercase|random item)\b", simple) or find_recipe(simple, recipes, 0.8) or find_recipe(simple, web.hows, 0.9) and re.search(web.web_only, simple))
    found = re.match(r"(?:what does|what do|what is|what'?s|whats|explain|define)(?: the| a| an)? ([\w.()]+)(?: (?:do|mean|work))?$", simple)
    if found:
        thing = found[1].replace("()", "")
        if "." in thing and in_reference(thing) or "(" in found[1] or hasattr(builtins, thing) and simple.endswith(" do"):
            return True
        return (since <= 3 or thing not in also_words) and (thing in words or thing in web.facts and thing not in tidy_words or any(thing in lesson["words"] for lesson in lessons))
    if answering:
        return False
    asked = simple if len(simple) > 3 else ""
    if re.search(r"\b(border|margin|padding|flexbox|viewport|css|modules|methods|classes|async|bubble sort|merge sort|roman numerals|fibonacci|factorial|canvas|new tab|list|string)\b", simple) and re.match(r"(what|how|teach|difference|first|sort|turn|remove|split|reverse|\w+ (of|sort)|write|list|show)\b", simple) and not re.match(r"(what are|give|tell|name|pick|choose|whats \w+ \w+|list (?!the|all|of|string|html|css|python))", simple):
        return True
    program = find_program(simple)[0]
    if program and len(key_words(simple)) > 1 and len(set(key_words(simple)) & set(program["words"])) > 1 and not re.search(r"\b(i|i'm|im|you|your|my|me|he|she|we|is|are|was|do|does|did|or|today|tell|who|why|where|when|what|flip a coin|roll|square root|pick|choose|name|play|time)\b", simple):
        return True
    return any(asked == option["name"] or asked == option["name"].replace(" game", "") for option in programs + web.pages) or simple in ("fibonacci", "fizzbuzz", "factorial") or bool(re.search(r"\bfunction (that|to|for)\b|\b(flexbox|viewport)\b", simple)) or bool(number_program(simple) and re.search(r"\b(even|odd|primes?|squares?|sum|average)\b", simple))

def web_active():
    return bool(last["code"]) and last["code"] == web.last["code"]

def web_reply(text, simple):
    """Everything about HTML, and "run it" or "fix it" when the code is a page."""
    typed = straighten(text)
    first, _, rest = typed.partition("\n")
    if rest.strip() and not web.looks_like_html(first) and web.looks_like_html(rest):
        web.reply(rest, tidy(rest), rest, find_recipe, find_page)
        last["code"] = web.last["code"] = rest.strip("\n")
        verb = re.search(r"\b(explain|run|show|open|preview|does)\b", tidy(first))
        return web_reply({"explain": "explain it", "does": "explain it"}.get(verb[1], "run it") if verb else "fix it", {"explain": "explain it", "does": "explain it"}.get(verb[1], "run it") if verb else "fix it")
    code = last["code"]
    if web_active():
        if re.fullmatch(r"(run|test|try|start|play|open|show|see|preview|view|launch)( me)?( it| this| that| the code| the page| the site| the website| my page| my site| my website| page| site)?( again)?", simple):
            web.show_page(code)
            return '(there it is. it\'s a real page, so you can click things)'
        if re.fullmatch(r"(show|see|print|give)( me)? (the |my )?(code|html)( again)?", simple):
            return show(code)
        if re.fullmatch(r"(fix|repair|correct|check)( it| this| that| my code| the code| my page| the page| my html| the html)?", simple):
            note("looking for mistakes")
            fixed, problems = web.check(code)
            if fixed == code:
                return "I can't fix these ones for you:\n\n" + "\n".join(f"line {line}: {message}" for line, message in problems) if problems else "I don't see any mistakes in the HTML."
            found = "\n".join(f"line {line}: {message}" for line, message in problems[:12])
            web.last["code"] = fixed
            return show(fixed, f"I found this:\n\n{found}\n\nHere's the fixed page:", 'Say "run it" to see it.')
        found = re.fullmatch(r"(?:explain|what does|how does|describe|walk me through)(?: it| this| that| the code| my code| the page)?(?: do| work| mean)?|(?:explain (?:this )?|what does )line (\d+)(?: do)?", simple)
        if found:
            note("reading the page")
            explained = web.explain(code)
            if found[1]:
                return next((line.strip() for line in explained.split("\n") if line.strip().startswith(f"line {found[1]}:")), f"There's nothing to explain on line {found[1]}.")
            return explained
        if re.fullmatch(r"(add|put) (some )?comments?( to it| in it)?|comment it", simple):
            return 'I can only add notes to Python. Say "explain it" and I\'ll go through the page.'
        if re.search(r"\bput (it|this|my (page|site|website)) (online|on the internet)|publish|host (it|this)", simple):
            return "Copy the code into a file called index.html. Then put it in a GitHub repository and connect it to Vercel, just like you did with me. You can also open the file in your browser to see it."
    if looks_like_code(typed) and not web.looks_like_html(typed):
        return None
    found = web.reply(text, simple, typed, find_recipe, find_page)
    if not found:
        return None
    code, answer = found
    if code:
        last["code"], last["fixed"], last["program"] = code, "", None
        web.last["code"] = code
    return answer

def reply(text, saved, save):
    """What Codex says back. Returns None if it isn't about code, so the rest of Jarvis can answer."""
    simple = tidy(text)
    saved.setdefault("code", {})
    saved.setdefault("challenges", [])
    code = last["code"]

    # "fix this" with the code pasted under it
    first, _, rest = straighten(text).partition("\n")
    if rest.strip() and not looks_like_code(first) and looks_like_code(rest):
        last["code"], last["fixed"], last["program"] = rest.strip("\n"), "", None
        asked = tidy(first).rstrip(":")
        verb = re.search(r"\b(fix|explain|run|wrong|error|broken|work|does|comments?)\b", asked)
        job = {"explain": "explain it", "does": "explain it", "run": "run it", "comment": "add comments", "comments": "add comments"}.get(verb[1] if verb else "", "fix it")
        return reply(job, saved, save)

    # Web pages
    if not web_active():
        web.last.update(code="", site=None, fixed="")
    # Just "game" or "coding" could mean lots of things, so he asks instead of guessing
    about_what = last.pop("asked", "")
    if about_what == "website" and 0 < len(simple.split()) < 7 and not re.search(r"\b(website|game|tool|app|coding|hi|hey|hello|make|run|stop|no|nothing|idk|nvm|never ?mind|yes|what|how|why)\b", simple):
        text = f"make a website about {text}"   # answering what the website should be about
        simple = tidy(text)

    last["choosing"] = False
    vague = "" if looks_like_code(text) else vague_answer(simple)
    if vague:
        last["choosing"] = True
        last["asked"] = "website" if vague.startswith("What's it about") else ""
        return vague
    answer = web_reply(text, simple)
    if answer is not None:
        return answer

    # Talking about the code you already have
    if re.fullmatch(r"(run|test|try|start|play|execute)( it| this| that| the code| the program| code| again| it again)?", simple):
        if not code:
            return "There's nothing to run yet. Ask me to make something, or type some Python."
        print('(running it, type /stop to quit)')
        problem = run_and_explain(code, session if last["challenge"] else {"__name__": "__main__"})
        return problem or "(done)"
    if re.fullmatch(r"(fix|repair|correct)( it| this| that| my code| the code| the error| the bug)?", simple):
        if not code:
            return "Show me the code first, then I'll look for mistakes."
        note("looking for mistakes")
        fixed = last["fixed"] or fix(code)
        if fixed:
            return show(fixed, "Here's the fixed version:", changes(code, fixed) + '\n\nSay "run it" to check.')
        problem = parse_error(code)
        return explain_error(problem, code) if problem else "I don't see a mistake Python would complain about. What is it doing wrong?"
    found = re.fullmatch(r"(explain|what does|how does|describe|walk me through)( it| this| that| the code| my code)?( do| work| mean)?|explain (?:this )?line (\d+)|what does line (\d+) do", simple)
    if found:
        if not code:
            return "Show me some code first, then I'll explain it."
        note("reading the code")
        number = found[4] or found[5]
        explained = explain_code(code)
        if number:
            return next((line.strip() for line in explained.split("\n") if line.strip().startswith(f"line {number}:")), f"There's nothing to explain on line {number}.")
        return explained
    if re.fullmatch(r"(show|see|print)( me)?( it| the code| my code| code)( again)?", simple) and code:
        return show(code)
    if re.fullmatch(r"(add|put) (some )?comments?( to it| in it)?|comment it", simple) and code:
        if parse_error(code):
            return "The code has a mistake in it, so say \"fix it\" first."
        note("reading the code")
        return show(add_comments(code), "Here it is with notes on every step:")
    found = re.fullmatch(r"(?:rename|change|call) (?:the )?(?:variable |function )?(\w+) (?:to|into) (\w+)(?: instead)?", simple)
    if found and code and re.search(rf"\b{found[1]}\b", code) and found[2].isidentifier() and not keyword.iskeyword(found[2]):
        note("renaming it everywhere")
        return show(rename(code, found[1], found[2]), f"I renamed {found[1]} to {found[2]} everywhere:")
    if last["program"] and numbers_in(simple) and re.match(r"(make|change|set|do|use|try|what about|how about|instead|but)\b", simple) and not find_program(re.sub(r"^\w+( it| the numbers?)?( to)?", "", simple))[0]:
        note("changing the numbers")
        return show(fill_in(last["program"], simple), "Changed it:")
    found = re.fullmatch(r"save( it| this| the code)?(?: as | called )(.+)", simple)
    if found and code:
        saved["code"][found[2]] = code
        save()
        return f"Saved it as \"{found[2]}\". Say \"open {found[2]}\" to get it back."
    if re.fullmatch(r"(my|saved) (codes?|programs?|files?)|(what did i save|list my code|show my (saved )?(codes|programs))", simple):
        return "Your saved code: " + ", ".join(saved["code"]) if saved["code"] else "You haven't saved any code yet. Say \"save it as my game\" after I make something."
    found = re.fullmatch(r"(?:open|load) (?:my )?(.+)", simple)
    if found and found[1] in saved["code"]:
        last["program"] = None
        if web.looks_like_html(saved["code"][found[1]]):
            web.last.update(code=saved["code"][found[1]], site=None, fixed="")
        return show(saved["code"][found[1]], f"Here's {found[1]}:")
    if re.fullmatch(r"what (can|do) you (make|write|code|build|know|do)|what can i (make|build|ask)|(list|show)( me)?( all)?( your)? programs|ideas|give me( an| some)? ideas?", simple):
        return what_he_knows()

    # Challenges
    if re.search(r"^(give me |start )?(a |an |another |new |next )?(coding )?challenge( me)?$", simple):
        note("picking a challenge")
        return new_challenge(saved["challenges"])
    if re.fullmatch(r"check( it| my code| my answer| this)?|did i (get it|do it)( right)?|is (it|this|that) right", simple):
        return check_challenge(saved["challenges"])
    if last["challenge"] and re.fullmatch(r"(give me )?(a )?(hint|help|solution|answer|the answer)|i give up|show me the answer", simple):
        if "hint" in simple or "help" in simple:
            return "Hint: " + last["challenge"]["hint"]
        solution, last["challenge"] = last["challenge"]["code"], None
        return show(solution, "Here's one way to do it:")

    # An error message from somewhere
    if re.search(r"\b[A-Z]\w*(Error|Exception)\b", text) or re.search(r"\b(error|traceback)\b", simple) and error_meaning(text):
        note("reading the error")
        found = re.findall(r"\b([A-Z]\w*(?:Error|Exception)\b.*)", text)
        meaning = error_meaning(found[-1] if found else text)
        if meaning:
            return meaning

    # Code you typed
    if looks_like_code(text):
        note("running your code")
        last["program"] = None
        typed = straighten(text)
        problem = run_and_explain(typed)
        return problem or ("" if last["printed"] else what_it_made(typed))

    # Other languages
    other = other_language(text)
    if other:
        return other

    # Everything in a module, or everything Python comes with
    found = re.fullmatch(r"(?:(?:what'?s|what is|what are|what does|whats|show me|list|tell me|explain)(?: all)?(?: the)? )?(?:everything )?(?:(?:functions?|methods?|things?|stuff)? ?(?:in|of|for) (?:the |a )?)?(\w+(?:\.\w+)?)(?: (?:module|library|functions|methods|have|do|in python))*", simple)
    if found and re.search(r"\b(module|library|functions|methods|everything in)\b", simple) and list_module(found[1]):
        note(f"reading Python's notes on {found[1]}")
        return list_module(found[1])
    if re.search(r"\b(what|which|list|all|show)\b.*\b(modules|libraries|standard library)\b", simple):
        load_reference()
        return "Python comes with all of these, and I know what's in them:\n\n" + ", ".join(name[1:] for name in reference if name.startswith("*")) + '\n\nAsk like "random module" or "what does shutil.copy do".'

    # What a word or function means
    found = re.fullmatch(r"(?:what does|what do|what is|what'?s|whats|explain|define|how does|how do i use|how to use|tell me about)(?: the| a| an)? [`'\"]?([\w. ()#+-]+?)[`'\"]?(?: do| mean| work| in python| in coding| function| method| in programming)*", simple)
    if simple in words:
        return words[simple]
    if found and not (simple.startswith("how") and find_recipe(simple, recipes, 0.9)):
        thing = re.sub(r" (function|method|do|mean|module|in python)$", "", found[1].strip()).strip()
        lesson = next((lesson for lesson in lessons if thing.rstrip("s") in [word.rstrip("s") for word in lesson["words"]]), None)
        if lesson and "." not in thing:
            return teach(lesson)
        if thing in words:
            note(f"looking up {thing}")
            return words[thing]
        original = re.search(re.escape(thing.split("(")[0]), text, re.I)
        about = python_notes(original[0] if original else thing) if re.search(r"[.(_]|function|method| do$", simple) or hasattr(builtins, thing) else ""
        if not about and "*" + thing in (load_reference() or reference):
            about = list_module(thing) or reference["*" + thing][1]
        if about:
            note(f"reading Python's notes on {thing}")
            return about

    # How do I...
    asks_how = re.match(r"(how (do|can|would|to|does)|teach me|show me how|learn|what is|what are|what'?s|explain|why|when should|help me with)\b", simple)
    lesson = None
    if not re.search(r"\d|\bwhat(?:'?s| is)? (?:the )?(?:time|day|date)\b", simple):
        lesson = find_lesson(simple)
        about_it = set(key_words(" ".join(lesson["words"]))) if lesson else set()
        other = [word for word in key_words(simple) if word not in about_it and word.rstrip("s") not in about_it]
        if len(other) > (1 if asks_how else 0):
            lesson = None
    program = find_program(simple)[0]
    if program and not asks_how and not set(key_words(program["name"])) <= set(key_words(simple)):
        program = None
    wants_exact = program and set(key_words(program["name"])) <= set(key_words(simple))
    recipe = None if wants_exact and not asks_how else find_recipe(simple, recipes, 0.72 if asks_how or not re.search(r"\b(i|i'm|you|your|he|she|we)\b", simple) else 0.9)
    if recipe and program and asks_how and wants_exact and len(program["name"].split()) > 1:
        recipe = None
    if recipe and lesson and not other and any(" " in word and word in simple and stem(word) for word in lesson["words"]):
        recipe = program = None   # "how do i sort a list" is exactly what a lesson is about
    if recipe and lesson and not other and not re.match(r"how (do|can|would|to)\b", simple) and not find_recipe(simple, recipes, 0.95):
        recipe = None
    if recipe:
        note("remembering how")
        last["program"] = None
        return show(recipe["code"], f"Here's how to {recipe['name']}:")
    if lesson and not (program and len(set(key_words(simple)) & set(program["words"])) > 1):
        return teach(lesson)

    # Make me a...
    if re.search(r"\b(make|build|create|code|write)( me)?( a| an| some)?( new| fun| cool| random| simple)*( video)? games?$", simple):
        return "Which one? I can make: " + ", ".join(program["name"] for program in programs if "game" in program["words"]) + "."
    about_code = re.search(r"\b(program|code|game|app|script|function|class|website|site|bot|python|clone|calculator|generator|checker|converter|solver|simulator|timer|loop|list)\b", simple)
    wants = re.search(r"\b(write|code|create|build|generate|program)\b|^make\b(?! (me (laugh|smile|happy|sad|feel)|sense|it|sure))|\bmake (me )?(a|an|the|some|something)\b", simple) or re.search(r"\b" + make_words + r"\b", simple) and about_code or asks_how and program
    built = re.search(r"\b(sum|total|average|squares?|cubes?|even|odd|primes?|numbers?|multiples|divisible|biggest|largest|smallest|sort|count|product)\b", simple) and number_program(simple)
    code, program, about = write_code(text) if wants or built or re.match(r"(print|say|set|repeat|ask|if|count|loop)\b(?! (you|i|me)\b)", simple) and not re.search(r"\?$", text.strip()) else (None, find_program(simple)[0], "")
    if code is None and not wants and isinstance(program, dict) and len(key_words(simple)) < 5 and not re.search(r"\b(you|your|i|i'm|im|my|is|are|was|like|love|hate|who|why|when)\b", simple.split(' calculator')[0] if about_code is None else ''):
        code, about = fill_in(program, simple), program["about"]
    if code:
        note("writing the code")
        problem = parse_error(code)
        if problem:
            code = fix(code) or code
        note("checking it for mistakes")
        last["program"] = program if isinstance(program, dict) else None
        return show(code, about + ":")
    if re.search(r"\b(function|method|module|way|something|command) (that|to|for|which)\b", simple) or asks_how and re.search(r"\b(python|code|program|function|method)\b", simple):
        close = search_reference(re.sub(r".*?\b(function|method|module|way|something|command) (that|to|for|which)\b", "", simple))
        if close:
            note("searching everything in Python")
            return "These look close:\n\n" + "\n\n".join(f"{name}{reference[name][0]}\n{reference[name][1]}" for name in close)
    if wants:
        close = [option["name"] for option in program or [] if isinstance(option, dict)] if isinstance(program, list) else []
        start = "I don't know how to write that one yet. "
        return start + (f"The closest things I know are: {', '.join(close)}." if close else 'Say "what can you make" to see what I know.') + " You can also describe it in small steps, like \"ask for my name then print name 3 times\"."
    return None

def options_for(word):
    return [program["name"] for program in programs if word in program["words"]]

def vague_answer(simple):
    """When a message only says what kind of thing, like "a game", ask which one."""
    kind = re.sub(r"^(?:(?:i'?m|i am|we'?re|just|maybe|probably|working on|making|building|coding|creating|i want|i need|let'?s|lets|make|build|code|create|do|play|write|me|to|a|an|some|my|new|cool|fun|simple|random|little|python|something|with|about|for)\b ?)+", "", simple).strip()
    if re.fullmatch(r"(i'?m |i am |just |we'?re )?(coding|programming|code|coding something|coding stuff|coding rn|coding right now|writing code|making something|building something|a project|my project|project|coding a project)", simple):
        return 'Nice, let\'s build something. What kind: a game, a website or a tool? Or type your code and I\'ll run it.'
    if re.fullmatch(r"(please |can you |could you )?(write|make|show|give)( me)? (some |a |any )?(code|python|program|python code|python program|something)|i (want to|wanna) (code|program)", simple):
        return 'Sure. What should it do? A game, a website or a tool? You can say something like "make a guessing game" or "a program that adds two numbers".'
    if re.fullmatch(r"(video ?)?games?", kind):
        return "What kind of game? I can make: " + ", ".join(options_for("game")) + '.\n\nI can make some that you tap and play on a web page too. Try "snake game in html".'
    if re.fullmatch(r"(web ?)?(sites?|pages?)", kind):
        return 'What\'s it about? Say something like "make a website about soccer with a list and a photo, black background".'
    if re.fullmatch(r"(tools?|apps?|programs?|scripts?|things?|stuff)", kind):
        return "What should it do? I can make things like a calculator, a to do list, a password generator, a budget tracker, a typing test or flashcards. You can also describe your own."
    # One word that fits a lot of programs, like "random" or "sort"
    asked = key_words(kind)
    if len(asked) == 1 and kind == simple and simple != "nothing":
        choices = options_for(asked[0])
        exact = [name for name in choices if set(key_words(name)) <= set(asked)]
        taught = any(simple.rstrip("s") == word.rstrip("s") for lesson in lessons for word in lesson["words"]) or simple in words
        if len(choices) > 2 and not exact and not taught:
            return "Which one? I can make: " + ", ".join(choices) + "."
    return ""

def what_it_made(code):
    """Code that prints nothing still did something, so say what."""
    made = []
    for node in ast.parse(code).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            made.append(node.name)
        elif isinstance(node, ast.Assign):
            made += [ast.unparse(target) for target in node.targets]
    return f"(got it, you can use {' and '.join(dict.fromkeys(made))} now)" if made else "(done)"

def teach(lesson):
    note(f"remembering {lesson['name']}")
    last["program"] = None
    return show(lesson["code"], lesson["about"])

def changes(old, new):
    before, after = old.split("\n"), new.split("\n")
    found = [line for line in difflib.ndiff(before, after) if line[:2] in ("- ", "+ ")]
    return "What changed:\n" + "\n".join(found[:12])
