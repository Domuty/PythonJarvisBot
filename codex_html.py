"""The web half of Jarvis Codex: he builds, shows, fixes and explains HTML, CSS and pages.

codex.py uses this file. What he knows is in codex_html.txt.
"""
import base64
import difflib
import html
import re

LIBRARY_FILE = "codex_html.txt"

tags, old_tags, facts, css, hows, pages = {}, {}, {}, {}, [], []
void = set("area base br col embed hr img input link meta source track wbr".split())
last = {"code": "", "site": None, "fixed": ""}
note = lambda step: None   # codex.py swaps this for the one that shows his thinking


def load_library(read_recipes):
    try:
        with open(LIBRARY_FILE, encoding="utf-8") as file:
            text = file.read()
    except OSError:
        return
    for block in re.split(r"\n(?=@@ )", text)[1:]:
        head, _, body = block.partition("\n")
        kind, *parts = [part.strip() for part in head[3:].split("|")]
        if kind == "tags":
            for line in filter(None, body.split("\n")):
                name, about, example = [part.strip() for part in line.split("|", 2)]
                (old_tags if name.startswith("!") else tags)[name.lstrip("!")] = (about, example)
        elif kind == "css":
            for line in filter(None, body.split("\n")):
                name, about, example = [part.strip() for part in line.split("|", 2)]
                css[name] = (about, example)
        elif kind == "facts":
            for line in filter(None, body.split("\n")):
                names, about = line.split(" = ", 1)
                facts.update(dict.fromkeys(names.split(", "), about))
        elif kind == "how":
            hows.extend(read_recipes(body))
        elif kind == "page":
            pages.append({"name": parts[0], "words": parts[1].split(), "about": parts[2], "code": body.strip("\n")})


# ---------- Reading HTML ----------

pieces = re.compile(r"(?P<comment><!--.*?-->|<!doctype[^>]*>)|(?P<raw><(?P<rawname>script|style)\b[^>]*>.*?</(?P=rawname)\s*>)|(?P<tag></?[a-zA-Z][\w-]*(?:\"[^\"<>]*\"|'[^'<>]*'|[^<>\"'])*[\"']?[^<>\"']*>?)|(?P<text>[^<]+|<)", re.S | re.I)

def looks_like_html(text):
    text = text.strip()
    found = re.match(r"<(!doctype|!--|/?([a-z][\w-]*))", text, re.I)
    if not found:
        return False
    name = (found[2] or "").lower()
    known = not name or name in tags or name in old_tags or "-" in name or bool(difflib.get_close_matches(name, tags, 1, 0.8))
    return known and not re.fullmatch(r"</?[\w-]+/?>?", text) and (">" in text or "\n" in text)

def looks_like_css(text):
    return bool(re.match(r"\s*[.#@:*\w][^{};=()\n]*(\([^)]*\))?[^{};=\n]*\{\s*[\w-]+\s*:[^}]*\}?\s*", text)) and any(name in text for name in css)

def attributes(tag):
    inside = re.sub(r"^<[\w-]+|/?>$", "", tag)
    return {name.lower(): (a or b or c or "") for name, a, b, c in re.findall(r"([^\s=\"'/<>]+)(?:\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s\"'>]+)))?", inside)}

# <li> closes the <li> before it, and a paragraph can't have big blocks in it
closes_itself = {"li": {"li"}, "dt": {"dt", "dd"}, "dd": {"dt", "dd"}, "tr": {"tr", "td", "th"}, "td": {"td", "th"}, "th": {"td", "th"}, "option": {"option"}}
walls = {"ul", "ol", "menu", "table", "select", "dl", "datalist"}
blocks = set("p div h1 h2 h3 h4 h5 h6 ul ol dl table section article header footer nav main aside form figure blockquote pre hr fieldset details".split())
swaps = {"center": ('<div style="text-align: center">', "</div>"), "strike": ("<s>", "</s>"), "tt": ("<code>", "</code>"), "acronym": ("<abbr>", "</abbr>"), "big": ('<span style="font-size: larger">', "</span>")}

def check(code):
    """Read a page and repair it on the way. Returns (the fixed page, what was wrong)."""
    done, problems, opened, ids, swapped = [], [], [], {}, []
    line = 1

    def wrong(message):
        problems.append((line, message))

    def close(name):
        # Put the closing tag right after the words, before any new lines
        ending = ""
        while done and not done[-1].strip():
            ending = done.pop() + ending
        if done and not done[-1].startswith("<"):
            words = done.pop()
            ending = words[len(words.rstrip()):] + ending
            done.append(words.rstrip())
        done.append(f"</{name}>")
        if ending:
            done.append(ending)

    for piece in pieces.finditer(code):
        text = piece[0]
        if piece["raw"]:
            if piece["rawname"].lower() == "style" and text.count("{") > text.count("}"):
                wrong("a CSS rule is missing its closing }")
                text = re.sub(r"\s*</style\s*>$", "\n" + "}" * (text.count("{") - text.count("}")) + "\n</style>", text)
            done.append(text)
        elif piece["tag"]:
            name = re.match(r"</?([\w-]+)", text)[1].lower()
            closing = text.startswith("</")
            if name not in tags and name not in old_tags and "-" not in name and not any(tag in ("svg", "math") for tag, at in opened):
                close_name = difflib.get_close_matches(name, tags, 1, 0.75)
                if close_name:
                    if not closing:
                        wrong(f"<{name}> isn't a tag. You probably meant <{close_name[0]}>")
                    text = re.sub(rf"^(</?){name}", rf"\1{close_name[0]}", text, flags=re.I)
                    name = close_name[0]
                elif not closing:
                    wrong(f"<{name}> isn't a real tag")
            rest = ""
            if not text.rstrip().endswith(">"):
                wrong(f"<{'/' if closing else ''}{name}> is missing its >")
                found = re.match(r"</?[\w-]+(?:\s+[\w-]+=(?:\"[^\"]*\"|'[^']*'|[^\s\"']+))*", text)
                rest, text = text[found.end():].lstrip(" "), found[0] + ">"
                text, rest = (text, rest if rest.strip() else rest)
            for quote in "\"'":
                if text.count(quote) % 2 and quote == '"':
                    wrong(f"<{name}> has a quote that never ends")
                    text = text[:-1].rstrip() + quote + ">"
            if closing:
                if name in void:
                    wrong(f"<{name}> never gets a closing tag, so </{name}> does nothing")
                    text = ""
                elif name in [tag for tag, at in opened]:
                    while opened[-1][0] != name:
                        inside, at = opened.pop()
                        if inside not in closes_itself and inside != "p":
                            problems.append((at, f"<{inside}> was never closed"))
                        close(inside)
                    opened.pop()
                    if name in swaps or name == "font":
                        text = swapped.pop() if swapped else text
                else:
                    wrong(f"</{name}> closes something that was never opened")
                    text = ""
            else:
                settings = attributes(text)
                if name in old_tags:
                    wrong(f"<{name}> is from old HTML. Use {old_tags[name][1]}")
                if name in swaps:
                    text, ending = swaps[name]
                    swapped.append(ending)
                elif name == "font":
                    style = "; ".join(filter(None, [f"color: {settings['color']}" if "color" in settings else "", f"font-family: {settings['face']}" if "face" in settings else ""]))
                    text = f'<span style="{style}">'
                    swapped.append("</span>")
                if name == "img" and "alt" not in settings:
                    wrong("this picture has no alt text, for people who can't see it")
                    text = re.sub(r"\s*/?>$", ' alt="">', text)
                if name == "a" and not {"href", "id", "name"} & set(settings):
                    wrong("this link has no href, so it goes nowhere")
                if settings.get("id"):
                    if settings["id"] in ids:
                        wrong(f"id \"{settings['id']}\" is already used on line {ids[settings['id']]}. An id has to be one of a kind")
                    ids.setdefault(settings["id"], line)
                # A heading is one line, so if a new tag starts on the next line it was never closed
                if opened and re.fullmatch(r"h[1-6]", opened[-1][0]) and "\n" in (done[-1] if done else "") and done[-1].strip() and done[-1].rstrip(" ").endswith("\n") and not re.search(rf"^[^<]*(<(?!/?h[1-6])[^>]*>[^<]*)*</{opened[-1][0]}>", code[piece.end():]):
                    inside, at = opened.pop()
                    problems.append((at, f"<{inside}> was never closed"))
                    close(inside)
                while opened and (opened[-1][0] in closes_itself.get(name, ()) or opened[-1][0] == "p" and name in blocks):
                    close(opened.pop()[0])
                if name not in void and not text.endswith("/>"):
                    opened.append((name, line))
            if text:
                done.append(text)
            if rest:
                done.append(rest)
        else:
            done.append(text)
        line += piece[0].count("\n")
    while opened:
        name, at = opened.pop()
        if name not in closes_itself and name != "p":
            problems.append((at, f"<{name}> was never closed"))
        close(name)
    fixed = "".join(done)
    if re.search(r"<html\b", code, re.I):
        line = 1
        if not re.match(r"\s*<!doctype", code, re.I):
            wrong("<!DOCTYPE html> is missing from the top")
            fixed = "<!DOCTYPE html>\n" + fixed.lstrip()
        if not re.search(r"<title\b", code, re.I):
            wrong("the page has no <title>")
            fixed = re.sub(r"(<head[^>]*>)", r"\1\n  <title>My page</title>", fixed, count=1, flags=re.I)
    return fixed, sorted(set(problems))

def explain(code):
    lines, depth, line = [], 0, 1
    for piece in pieces.finditer(code):
        text, space = piece[0], "   " * max(0, depth)
        if piece["raw"]:
            if piece["rawname"].lower() == "style":
                lines.append(f"{space}line {line}: <style> holds the CSS:")
                lines += [f"{space}   {about}" for about in explain_css(re.sub(r"</?style[^>]*>", "", text))]
            else:
                names = re.findall(r"function (\w+)|(?:const|let) (\w+) = (?:async )?(?:\([^)]*\)|\w+) =>", text)
                made = ", ".join(a or b for a, b in names)
                events = ", ".join(dict.fromkeys(re.findall(r"addEventListener\(\s*[\"'](\w+)", text)))
                lines.append(f"{space}line {line}: <script> runs JavaScript" + (f". It makes {made}" if made else "") + (f" and listens for {events}" if events else ""))
        elif piece["tag"]:
            name = re.match(r"</?([\w-]+)", text)[1].lower()
            if text.startswith("</"):
                depth -= name not in void
            else:
                about = tags.get(name, old_tags.get(name, ("is a custom tag", "")))[0].split(". ")[0]
                settings = attributes(text)
                extra = [f"{key} is {settings[key]!r}" for key in ("id", "class", "href", "src", "type", "name", "placeholder", "alt") if settings.get(key)]
                extra += [f"on {key[2:]} it runs JavaScript" for key in settings if key.startswith("on")]
                words = re.match(r"\s*([^<\n]{1,50})", code[piece.end():])
                shown = f': "{words[1].strip()}"' if words and words[1].strip() and name not in void else ""
                lines.append(f"{space}line {line}: <{name}> {about}{shown}" + (f" ({', '.join(extra[:3])})" if extra else ""))
                depth += name not in void and not text.endswith("/>")
        line += text.count("\n")
    if len(lines) > 45:
        lines = lines[:45] + [f"...and {len(lines) - 45} more parts like that"]
    return "\n".join(lines)

def explain_css(code):
    lines = []
    for selector, rules in re.findall(r"([^{}]+)\{([^{}]*)\}?", re.sub(r"/\*.*?\*/", "", code, flags=re.S)):
        said = []
        for name, value in re.findall(r"([\w-]+)\s*:\s*([^;]+)", rules):
            about = css.get(name, css.get(name.split("-")[0], ("is a style", "")))[0].split(". ")[0]
            said.append(f"{name}: {value.strip()} ({about})")
        if said:
            lines.append(f"{' '.join(selector.split())} gets " + "; ".join(said[:6]))
    return lines


# ---------- Building a website from what you ask for ----------

colors = set("""black white red green blue yellow orange purple pink brown gray grey gold silver lime cyan aqua teal navy maroon olive magenta violet indigo coral salmon
tomato crimson turquoise lavender beige khaki tan chocolate plum orchid skyblue lightblue darkblue lightgreen darkgreen darkred royalblue seagreen limegreen hotpink deeppink
midnightblue steelblue firebrick darkorange lightyellow lightgray darkgray slategray mintcream""".split())
dark = set("black blue purple brown navy maroon indigo teal green darkblue darkgreen darkred midnightblue firebrick crimson royalblue seagreen slategray darkgray gray grey chocolate red olive steelblue".split())
themes = {"dark": ("black", "white", "deepskyblue"), "light": ("white", "black", "royalblue"), "neon": ("black", "lime", "magenta"), "hacker": ("black", "lime", "lime"), "jarvis": ("black", "lime", "lime"),
          "ocean": ("midnightblue", "white", "turquoise"), "sunset": ("darkorange", "black", "crimson"), "forest": ("darkgreen", "white", "gold"), "candy": ("pink", "black", "deeppink"), "fancy": ("black", "white", "gold")}
fonts = {"times": '"Times New Roman", serif', "arial": "Arial, sans-serif", "comic": '"Comic Sans MS", cursive', "courier": '"Courier New", monospace', "georgia": "Georgia, serif", "verdana": "Verdana, sans-serif", "impact": "Impact, sans-serif", "monospace": "monospace", "serif": "serif", "sans": "system-ui, sans-serif"}

part_words = [("nav", r"nav\w*|menu|links?\b(?! to)"), ("list", r"lists?|bullet points"), ("table", r"tables?|leaderboard|scoreboard|schedule"), ("gallery", r"gallery|pictures|images|photos|slideshow"), ("image", r"image|picture|photo|logo"),
              ("video", r"videos?"), ("music", r"music|audio|song"), ("form", r"(?:contact |sign ?up )?forms?|contact(?: section| page| info)?"), ("counter", r"(?:click )?counter|like button"), ("dark", r"dark mode(?: button| switch)?|theme (?:button|switch)"), ("popup", r"pop ?up|modal"),
              ("faq", r"faqs?|questions|accordion"), ("cards", r"cards?|features"), ("quote", r"quotes?|testimonials?"), ("countdown", r"count ?down|timer"), ("clock", r"clock|the time"), ("search", r"search(?: bar| box)?"),
              ("about", r"about(?: me| us)? section|bio|paragraph|text about|some text|description"), ("progress", r"progress bars?|skills?"), ("map", r"map"), ("footer", r"footer"), ("button", r"buttons?")]
default_parts = ["nav", "about", "cards", "list", "form", "footer"]

def say(text):
    return html.escape(str(text), quote=True)

def listed(text):
    """ "pizza, tacos and sushi" -> three things """
    return [thing.strip(" .") for thing in re.split(r",\s*(?:and )?| and ", text) if thing.strip(" .")][:12]

def build_part(part, site):
    kind, info = part["kind"], part.get("info", "")
    topic = site["topic"] or "this page"
    items = listed(info) if info else []
    big = topic[:1].upper() + topic[1:]
    picture = "data:image/svg+xml," + "%3Csvg xmlns='http://www.w3.org/2000/svg' width='400' height='240'%3E%3Crect width='400' height='240' fill='%23888'/%3E%3Ctext x='200' y='130' fill='white' font-size='28' text-anchor='middle'%3EYour picture%3C/text%3E%3C/svg%3E"
    if kind == "about":
        return f'<section id="about">\n  <h2>About</h2>\n  <p>{say(info) if info else f"Welcome! This page is all about {say(topic)}. Change these words to your own."}</p>\n</section>'
    if kind == "list":
        things = items or [f"First thing about {topic}", "Second thing", "Third thing"]
        return f'<section id="list">\n  <h2>{"My list" if items else "Good to know"}</h2>\n  <ul>\n' + "\n".join(f"    <li>{say(item)}</li>" for item in things) + "\n  </ul>\n</section>"
    if kind == "table":
        rows = items or ["Sam", "Alex", "Max"]
        return '<section id="table">\n  <h2>Table</h2>\n  <table>\n    <tr><th>Name</th><th>Score</th></tr>\n' + "\n".join(f"    <tr><td>{say(row)}</td><td>{10 - i}</td></tr>" for i, row in enumerate(rows)) + "\n  </table>\n</section>"
    if kind == "cards":
        things = items or ["News", "Favorites", "Facts"]
        return f'<section id="cards">\n  <h2>More about {say(topic)}</h2>\n  <div class="cards">\n' + "\n".join(f'    <article class="card"><h3>{say(item)}</h3><p>Write about {say(item.lower())} here.</p></article>' for item in things) + "\n  </div>\n</section>"
    if kind == "image":
        return f'<!-- Swap the src for your own picture, like src="photo.jpg" -->\n<img src="{picture}" alt="{say(info or big)}">'
    if kind == "gallery":
        return '<section id="gallery">\n  <h2>Gallery</h2>\n  <div class="cards">\n' + "\n".join(f'    <img src="{picture}" alt="{say(big)} picture {i}">' for i in (1, 2, 3)) + "\n  </div>\n</section>"
    if kind == "video":
        return '<section id="video">\n  <h2>Watch</h2>\n  <!-- Put your video file next to this page -->\n  <video src="video.mp4" controls></video>\n</section>'
    if kind == "music":
        return '<section id="music">\n  <h2>Listen</h2>\n  <!-- Put your sound file next to this page -->\n  <audio src="song.mp3" controls></audio>\n</section>'
    if kind == "form":
        return '''<section id="contact">
  <h2>Contact</h2>
  <form onsubmit="event.preventDefault(); thanks.textContent = 'Thanks, ' + this.person.value + '!'">
    <label>Name <input name="person" required></label>
    <label>Email <input name="email" type="email" required></label>
    <label>Message <textarea name="message" rows="3"></textarea></label>
    <button>Send</button>
  </form>
  <p id="thanks"></p>
</section>'''
    if kind == "button":
        words = info or "Click me"
        return f'<p><button type="button" onclick="this.textContent = \'You clicked it!\'">{say(words)}</button></p>'
    if kind == "counter":
        return '<p><button type="button" onclick="likes.textContent = Number(likes.textContent) + 1">Likes: <span id="likes">0</span></button></p>'
    if kind == "dark":
        return '<p><button type="button" onclick="document.body.classList.toggle(\'flip\')">Light or dark</button></p>'
    if kind == "popup":
        return f'<dialog id="popup">\n  <p>{say(info or "Hello from the popup!")}</p>\n  <button onclick="popup.close()">Close</button>\n</dialog>\n<p><button onclick="popup.showModal()">Open the popup</button></p>'
    if kind == "faq":
        return f'<section id="faq">\n  <h2>Questions</h2>\n  <details><summary>What is this page about?</summary><p>{say(big)}.</p></details>\n  <details><summary>Who made it?</summary><p>Me, with help from Jarvis.</p></details>\n</section>'
    if kind == "quote":
        return f'<blockquote>{say(info or "Put your favorite quote here.")}</blockquote>'
    if kind == "countdown":
        return '''<section id="countdown">
  <h2>Countdown to New Year</h2>
  <p class="big" id="left"></p>
  <script>
    const newYear = new Date(new Date().getFullYear() + 1, 0, 1);
    const countDown = () => {
      const seconds = Math.floor((newYear - new Date()) / 1000);
      document.getElementById("left").textContent = `${Math.floor(seconds / 86400)}d ${Math.floor(seconds / 3600) % 24}h ${Math.floor(seconds / 60) % 60}m ${seconds % 60}s`;
    };
    countDown();
    setInterval(countDown, 1000);
  </script>
</section>'''
    if kind == "clock":
        return '''<p class="big" id="clock"></p>
<script>
  const showTime = () => document.getElementById("clock").textContent = new Date().toLocaleTimeString();
  showTime();
  setInterval(showTime, 1000);
</script>'''
    if kind == "search":
        return '''<search>
  <input type="search" placeholder="Search this page" aria-label="Search" oninput="find(this.value)">
</search>
<script>
  function find(words) {
    document.querySelectorAll("li, .card").forEach(thing => thing.hidden = !thing.textContent.toLowerCase().includes(words.toLowerCase()));
  }
</script>'''
    if kind == "progress":
        return '<section id="skills">\n  <h2>Skills</h2>\n' + "\n".join(f'  <label>{say(item)} <progress value="{90 - i * 15}" max="100"></progress></label>' for i, item in enumerate(items or ["Practice", "Speed", "Teamwork"])) + "\n</section>"
    if kind == "map":
        return '<!-- On Google Maps press Share, then Embed a map, and paste what it gives you here -->\n<p>Your map goes here.</p>'
    return ""

def build_site(site):
    parts = [part for part in site["parts"] if part["kind"] not in ("nav", "footer")]
    body = "\n\n".join(filter(None, [build_part(part, site) for part in parts]))
    kinds = [part["kind"] for part in site["parts"]]
    links = [(name, title) for name, title in re.findall(r'<section id="(\w+)">\s*<h2>([^<]+)</h2>', body)]
    nav = '  <nav>\n' + "\n".join(f'    <a href="#{name}">{title}</a>' for name, title in links) + "\n  </nav>\n" if "nav" in kinds and links else ""
    footer = f'\n\n<footer>\n  <p>&copy; {say(site["title"])}</p>\n</footer>' if "footer" in kinds else ""
    rules = [f'body {{ margin: 0; background: {site["bg"]}; color: {site["color"]}; font-family: {site["font"]}; line-height: 1.5; }}',
             "header, footer { text-align: center; padding: 20px; }", "main { max-width: 700px; margin: auto; padding: 0 20px; }", f'h1, h2 {{ color: {site["accent"]}; }}']
    if nav:
        rules += ["nav { display: flex; flex-wrap: wrap; gap: 16px; justify-content: center; }", f'a {{ color: {site["accent"]}; }}']
    if re.search(r"<(img|video)", body):
        rules.append("img, video { max-width: 100%; border-radius: 12px; }")
    if "cards" in body:
        rules += [".cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 16px; }", f'.card {{ border: 1px solid {site["accent"]}; border-radius: 12px; padding: 12px; }}', "[hidden] { display: none; }"]
    if "<button" in body:
        rules.append(f'button {{ padding: 10px 18px; font: inherit; background: {site["accent"]}; color: {"white" if site["accent"] in dark else "black"}; border: 0; border-radius: 8px; cursor: pointer; }}')
    if "<label" in body:
        rules += ["label { display: block; margin: 10px 0; }", "input, textarea { display: block; width: 100%; box-sizing: border-box; padding: 8px; font: inherit; }"]
    if "<table" in body:
        rules += ["table { width: 100%; border-collapse: collapse; }", "th, td { border: 1px solid; padding: 8px; text-align: left; }"]
    if 'class="big"' in body:
        rules.append(".big { font-size: 2rem; text-align: center; }")
    if "blockquote" in body:
        rules.append(f'blockquote {{ border-left: 4px solid {site["accent"]}; margin: 20px 0; padding-left: 16px; font-style: italic; }}')
    if "classList" in body:
        rules.append(f'body.flip {{ background: {site["color"]}; color: {site["bg"]}; }}')
    style = "\n".join("    " + rule for rule in rules)
    inside = "\n".join("  " + line if line else "" for line in body.split("\n"))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{say(site["title"])}</title>
  <style>
{style}
  </style>
</head>
<body>

<header>
  <h1>{say(site["title"])}</h1>
{nav}</header>

<main>
{inside}
</main>{footer}

</body>
</html>'''

def find_parts(text):
    """Every part you named, in the order you named it, with what goes in it."""
    found = []
    for kind, pattern in part_words:
        for hit in re.finditer(rf"\b(?:{pattern})\b", text, re.I):
            if not any(start < hit.end() and hit.start() < end for start, end, name in found):
                found.append((hit.start(), hit.end(), kind))
                break
    found.sort()
    parts = []
    for i, (start, end, kind) in enumerate(found):
        rest = text[end:found[i + 1][0] if i + 1 < len(found) else len(text)]
        rest = re.sub(r"(?:,|\band\b|\bwith\b|\ba\b|\ban\b|\bsome\b|\bthe\b|\bmy\b|\s)+$", "", rest)
        of = re.match(r"\s*(?:of|that says?|saying|called|with|about|for|:)\s+(?:my |the |some )?(.+)", rest, re.I)
        info = of[1].strip(" .\"'") if of else ""
        info = re.split(r",? (?:and |with |in )?(?:an? )?(?:\w+ )?(?:background|text color|theme|font)\b", info)[0]
        parts.append({"kind": kind, "info": info})
    return parts

def find_look(text, site):
    lower = text.lower()
    known = "|".join(sorted(colors, key=len, reverse=True)) + r"|#[0-9a-f]{3,8}"
    changed = False
    for name, look in themes.items():
        if re.search(rf"\b{name}\b(?! mode (?:button|switch))(?: (?:theme|mode|style|colors?|website|site|page|looking|look)|$)", lower):
            site["bg"], site["color"], site["accent"] = look
            changed = True
    background = re.search(rf"background(?: color)?(?: (?:to|be|is|in|as))? (?:be )?({known})\b", lower) or re.search(rf"({known}) (?:background|website|site|page|web ?page|theme)\b", lower)
    if background:
        site["bg"] = background[1]
        site["color"] = "white" if background[1] in dark else "black"
        if site["accent"] == site["bg"] or site["accent"] == "deepskyblue" and background[1] not in dark:
            site["accent"] = "gold" if background[1] in dark else "darkblue"
        changed = True
    words = re.search(rf"(?:text|words|writing|font|letters)(?: colou?r)?(?: (?:to|be|is|in))? (?:be )?({known})\b", lower) or re.search(rf"({known}) (?:text|words|writing|letters)\b", lower)
    if words:
        site["color"] = words[1]
        changed = True
    accent = re.search(rf"(?:buttons?|links?|headings?|titles?|accent)(?: colou?r)?(?: (?:to|be|is|in))? (?:be )?({known})\b", lower) or re.search(rf"({known}) (?:buttons?|links?|headings?|titles?|accent)\b", lower)
    if accent:
        site["accent"] = accent[1]
        changed = True
    for name, font in fonts.items():
        if re.search(rf"\b{name}\b(?: new roman| sans| new)?(?: ms)?(?: font)?$|\b{name}\b[\w ]* font|font[\w ]* {name}\b", lower) and "font" in lower:
            site["font"] = font
            changed = True
    return changed

def new_site(text):
    text = re.sub(r"\s+", " ", text.strip().rstrip(".!?"))
    called = re.search(r"\b(?:called|named|titled) [\"']?(.+?)[\"']?(?= (?:with|that|about|and|in|for|which|using)\b|,|$)", text, re.I)
    about = re.search(r"\b(?:about|for|on) (?:my |the |a |an )?(.+?)(?= (?:with|that|called|named|titled|in|which|using)\b| and (?:an? |some |the |my |it |make |use |\w+ (?:background|text|theme))|,|$)", text, re.I)
    topic = about[1].strip("\"' ") if about else ""
    if re.fullmatch(r"me|myself|school|", topic.lower()):
        topic = {"me": "me", "myself": "me"}.get(topic.lower(), topic)
    if not topic:
        kind = re.search(r"\b([a-z]+) (?:website|web ?page|page|site)\b", text, re.I)
        if kind and kind[1].lower() not in colors | set(themes) | set("a an the my new cool simple html html5 web basic whole full nice good home landing this fun random awesome css".split()):
            topic = kind[1].lower()
    title = called[1] if called else {"": "My Website", "me": "About Me"}.get(topic, topic.title() if topic.islower() else topic)
    rest = text
    for used in (called, about):
        if used:
            rest = rest.replace(used[0], " ")
    site = {"title": title, "topic": topic, "parts": find_parts(rest), "bg": "white", "color": "black", "accent": "royalblue", "font": "system-ui, sans-serif"}
    find_look(rest, site)
    named = bool(site["parts"])
    if not named:
        site["parts"] = [{"kind": kind} for kind in default_parts]
    elif "about" not in [part["kind"] for part in site["parts"]]:
        site["parts"].insert(0, {"kind": "about"})
    return site

def change_site(text, simple):
    """ "make the background blue", "add a button that says Play", "remove the list" """
    site = last["site"]
    title = re.search(r"\b(?:change|make|set|rename) (?:the )?(?:title|name|heading|website|site|page|it)(?: name| title)? (?:to|into|be) (?:called )?[\"']?(.+?)[\"']?$|\b(?:call|name) (?:it|the (?:page|site|website)) [\"']?(.+?)[\"']?$", text.strip().rstrip(".!"), re.I)
    adding = re.match(r"(?:now )?(?:add|put|include|give it|give me|insert)\b(.+)", simple)
    removing = re.match(r"(?:now )?(?:remove|delete|take out|take off|get rid of|take away)\b(.+)", simple)
    if site:
        if adding:
            typed = re.search(r"\b(?:add|put|include|give it|give me|insert)\b(.+)", text, re.I)
            parts = find_parts(typed[1] if typed else adding[1])
            if parts:
                spot = next((i for i, part in enumerate(site["parts"]) if part["kind"] == "footer"), len(site["parts"]))
                have = [part["kind"] for part in site["parts"]]
                for part in parts:
                    if part["kind"] in have and part["kind"] not in ("button", "image", "quote"):
                        site["parts"][have.index(part["kind"])] = part
                    else:
                        site["parts"].insert(spot, part)
                        spot += 1
                return "Added it"
        if removing:
            kinds = [part["kind"] for part in find_parts(removing[1])]
            left = [part for part in site["parts"] if part["kind"] not in kinds]
            if len(left) < len(site["parts"]):
                site["parts"] = left
                return "Took it out"
            return ""
        if find_look(simple, site):
            return "Changed the look"
        if title:
            site["title"] = title[1] or title[2]
            return "Changed the title"
        return ""
    # A page that isn't one of his built ones still gets simple changes
    code, look = last["code"], {"bg": "", "color": "", "accent": "", "font": ""}
    if removing or not find_look(simple, look) and not title and not adding:
        return ""
    if adding:
        parts = find_parts(adding[1])
        if not parts:
            return ""
        plain = {"topic": "", "title": "My page"}
        extra = "\n".join(build_part(part, plain) for part in parts)
        code = re.sub(r"(</body>)", lambda end: extra + "\n" + end[1], code, count=1) if "</body>" in code else code + "\n" + extra
    elif title and not look["bg"]:
        code = re.sub(r"(<title>)[^<]*", lambda start: start[1] + say(title[1] or title[2]), code)
        code = re.sub(r"(<h1[^>]*>)[^<]*", lambda start: start[1] + say(title[1] or title[2]), code, count=1)
    else:
        rules = "; ".join(f"{name}: {value}" for name, value in (("background", look["bg"]), ("color", look["color"]), ("font-family", look["font"])) if value)
        style = f"<style>\n  body {{ {rules}; }}\n" + (f"  button, h1, h2, a {{ color: {look['accent']}; }}\n" if look["accent"] else "") + "</style>"
        code = code.replace("</head>", style + "\n</head>", 1) if "</head>" in code else code + "\n" + style
    if code == last["code"]:
        return ""
    last["code"] = code
    return "Changed it"


# ---------- Showing a page in the chat ----------

def full_page(code, title="My page"):
    """Wrap a piece of HTML so it's a whole page."""
    if re.search(r"<(html|!doctype)", code, re.I):
        return code
    head = re.findall(r"(?:<style\b.*?</style>|<link\b[^>]*>|<meta\b[^>]*>|<title\b.*?</title>)", code, re.S | re.I)
    first = "\n".join(head) if code.lstrip().startswith(("<style", "<link", "<meta", "<title")) else ""
    if first:
        for part in head:
            code = code.replace(part, "", 1)
    head = "\n".join(filter(None, ['<meta charset="utf-8">', "" if "viewport" in first else '<meta name="viewport" content="width=device-width, initial-scale=1">', "" if "<title" in first else f"<title>{say(title)}</title>", first]))
    return f'<!DOCTYPE html>\n<html lang="en">\n<head>\n{head}\n</head>\n<body>\n{code.strip()}\n</body>\n</html>'

def show_page(code):
    # The page on the website knows this code and turns it into a little window
    print(f"\x1b]html;{base64.b64encode(full_page(code).encode()).decode()}\x07", flush=True)


# ---------- Answering ----------

web_words = r"\b(html5?|css3?|web ?sites?|web ?pages?|home ?page|landing page|site|tags?|javascript|js|canvas|browser)\b|</?\w+"
web_only = r"\b(button|link|image|picture|navbar|nav bar|navigation|hover|div|popup|modal|dropdown|form|checkbox|slider|video|hyperlink|stylesheet|favicon|iframe|gradient|flexbox|grid layout|carousel|slideshow|tabs|accordion|dark mode|neon|responsive|media query|localstorage|svg|spinner|glow|glowing)\b"
make = r"^(?:make|build|create|write|code|design|give me|show me|i want|i need|generate)\b"

def describe_tag(name):
    if name in tags:
        about, example = tags[name]
        ending = "It has nothing inside, so it doesn't get a closing tag." if name in void else ""
        return f"<{name}> {about}." + (f" {ending}" if ending else "") + f"\n\n{example}", example
    if name in old_tags:
        about, now = old_tags[name]
        return f"<{name}> {about}, but it's from old HTML and not part of HTML5. Use this now: {now}", ""
    return "", ""

def describe_css(name):
    about, example = css[name]
    return f"{name} {about}.\n\n{example}"

def reply(text, simple, typed, find_recipe, find_page):
    """What he says about web pages. None means it isn't about the web."""
    active = bool(last["code"])
    shows = lambda code, about, tip='Say "run it" to see it, or "explain it".': (code, f"{about}\n\n{code}\n\n{tip}")
    changed = lambda about, site=True: shows(build_site(last["site"]) if last["site"] else last["code"], about + ":")

    # Code you pasted or typed
    if looks_like_html(typed):
        note("reading your page")
        fixed, problems = check(typed)
        last.update(site=None, fixed=fixed if problems else "")
        if problems:
            return typed, "I found " + ("a problem" if len(problems) == 1 else f"{len(problems)} problems") + ":\n\n" + "\n".join(f"line {line}: {message}" for line, message in problems[:12]) + ('\n\nSay "fix it" and I\'ll fix what I can, or "run it" to see it like this.' if fixed != typed else '\n\nSay "run it" to see it.')
        return typed, 'That looks right to me. Say "run it" to see it, or "explain it".'
    if looks_like_css(typed):
        note("reading your CSS")
        return None, "\n".join(explain_css(typed)) or None

    # What a tag, a style or a word means
    bare = re.fullmatch(r"<?/?([\w-]+)/?>?", simple)
    asked = re.fullmatch(r"(?:what(?:'?s| is| are| does)?|whats|explain|define|tell me about|how do i use|how to use|show me|when do i use)? ?(?:the |a |an )?(<?/?([\w@:-]+)/?>?)(?: (tags?|elements?|attributes?|property|in html5?|in css|html|css))*(?: do| mean| for| used for| work)*(?: in (?:html5?|css))?", simple)
    if asked:
        name, by_name = asked[2], bool(re.search(r"[<>]|\b(tags?|elements?|html5?)\b", simple))
        note_it = lambda: note(f"looking up {name}")
        if by_name and "css" not in simple and (name not in facts or re.search(r"<|tag|element", simple)) and describe_tag(name)[0]:
            note_it()
            about, example = describe_tag(name)
            return example or None, about
        if name in css and ("-" in name or re.search(r"\b(css|property|style)\b", simple) or active and name not in tags):
            note_it()
            return css[name][1] and None, describe_css(name)
        if name in facts and name not in ("event", "events", "required", "disabled"):
            note_it()
            return None, facts[name]
        if bare is None and active and name in tags and len(name) > 1:
            note_it()
            about, example = describe_tag(name)
            return example, about
    fact = re.sub(r"^(what(?:'?s| is| are| does| do)?|whats|explain|define|tell me about|why use|how does|difference between|what'?s the difference between)( the| a| an)? | (mean|do|work|in html5?|in css|for)$", "", re.sub(r" (mean|do|work|in html5?|in css)$", "", simple))
    if fact in facts and (re.search(web_words, simple) or fact not in ("element", "elements", "event", "events", "attribute", "attributes")):
        note(f"looking up {fact}")
        return None, facts[fact]
    if re.search(r"\b(all|every|list|what)\b.*\b(html5? )?tags\b", simple):
        note("remembering every tag")
        return None, f"I know all {len(tags)} HTML5 tags:\n\n" + " ".join(f"<{name}>" for name in tags) + '\n\nAsk me about any of them, like "what does <details> do".'
    if re.search(r"\b(all|every|list|what)\b.*\bcss (properties|styles|rules)\b", simple):
        return None, "CSS I know:\n\n" + ", ".join(css) + '\n\nAsk like "what does border-radius do".'
    if re.fullmatch(r"(teach me|learn|how do i (?:learn|start|use|write|code)|explain|what is|show me|start|i want to learn)?( how to (?:use|write|code|make))?( the basics of| basic| in)? ?(html5?|css|web ?pages?|html and css)( basics| tutorial| lesson)?", simple) and not re.search(make + " a", simple):
        code = next(how["code"] for how in hows if how["name"] == "make a page skeleton") if hows else ""
        about = facts["html"] + "\n\nEvery page has the same bones: <head> holds facts about the page, and <body> holds everything you see. CSS makes it pretty and JavaScript makes it do things."
        return shows(code, about, 'Say "run it" to see it. Then try "how do i add an image in html" or "make a website about soccer".')

    explicit = re.search(web_words, simple)
    web = explicit or re.search(web_only, simple)

    # Changing the page you have
    if active and not re.search(r"\b(python|function|variable)\b", simple) and re.match(r"(now |also |ok |and )*(make (the|it|my|its|all)|change|set|add|put|include|remove|delete|take|get rid|call it|name it|name the|rename the|give it|turn|insert|use)\b", simple):
        words = re.sub(r"^(now |also |ok |and )+", "", simple)
        did = change_site(text, words)
        if did:
            note("changing your page")
            return changed(did)

    # Whole pages: games, tools and websites
    wants = re.search(make, simple) or re.search(r"\b(website|web ?page|html page|site)\b", simple) and not re.match(r"(how|what|why|when|where|who|is|are|can|do|does|i |my |the )", simple)
    if explicit and (wants or not re.match(r"(how|what|why|when|where|who|is|are|can|do|does)\b", simple)):
        page = find_page(simple)
        if page:
            note("writing the page")
            last["site"] = None
            return shows(full_page(page["code"], page["name"].title()), page["about"] + ":")
    if wants and re.search(r"\b(web ?sites?|web ?pages?|home ?page|landing page|site|html5? page|page)\b", simple) and not re.search(r"\b(python|scrap\w+|download|read)\b", simple):
        note("planning the page")
        last["site"] = new_site(text)
        note("writing the HTML and CSS")
        return changed(f"Here's {last['site']['title']}", True)[0], f"Here's {last['site']['title']}:\n\n{build_site(last['site'])}\n\n" + 'Say "run it" to see it. Then change it, like "make the background navy", "add a video" or "change the title to Goal Zone".'

    # How to do one thing
    if (web or active) and not re.search(r"\bpython\b", simple):
        how = find_recipe(simple, hows, 0.62 if explicit else 0.74)
        if how:
            note("remembering how")
            return shows(how["code"], f"Here's how to {how['name']}:")
    if explicit and wants:
        parts = find_parts(text)
        if parts:
            plain = {"topic": "", "title": "My page"}
            last["site"] = None
            note("writing the HTML")
            return shows("\n".join(build_part(part, plain) for part in parts), "Here you go:")
    return None
