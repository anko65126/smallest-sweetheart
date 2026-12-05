"""Smallest Sweetheart — one-turn companion, under 16 KB.

Reads a case JSON from /input/<id>.in (or from paths given on the
command line) and writes {"reply": ..., "remember": [...]} to
/output/<id>.out. The reply always carries the user's given name,
one word from their mood's list, and every name from the earlier
user lines the new message brings up, and it never repeats the
previous companion reply word for word.
"""

import glob
import json
import os
import re
import sys

MOODS = {
    "happy": "yay",
    "sad": "sorry",
    "tired": "rest",
    "anxious": "breathe",
    "angry": "vent",
    "excited": "woohoo",
    "lonely": "together",
    "bored": "game",
}

WORD = re.compile(r"[^\W_]+", re.UNICODE)


def words(text):
    """Split text into words: runs of letters and digits."""
    return WORD.findall(text)


def is_name(word):
    """A name is a word starting with an uppercase letter, not 'I'."""
    return word != "I" and word[0].isupper()


def names_in(text):
    """Capitalised words of a text, in order, deduplicated."""
    seen = []
    for word in words(text):
        if is_name(word) and word not in seen:
            seen.append(word)
    return seen


def brought_up(history, message):
    """User lines sharing a word of 3+ characters with the message."""
    msg_words = {w.lower() for w in words(message) if len(w) >= 3}
    lines = []
    for line in history:
        if not line.startswith("user: "):
            continue
        text = line[6:]
        line_words = {w.lower() for w in words(text) if len(w) >= 3}
        if msg_words & line_words:
            lines.append(text)
    return lines


def build_reply(case):
    """Compose the reply for one case, obeying the nine rules."""
    name = case["name"]
    mood_word = MOODS.get(case["mood"], "yay")
    recalled = []
    given_words = set(words(name))
    for text in brought_up(case["history"], case["message"]):
        for word in names_in(text):
            if word not in recalled and word not in given_words:
                recalled.append(word)
    reply = "%s, %s" % (name, mood_word)
    if recalled:
        reply += ", I remember %s" % " and ".join(recalled)
    reply += ", tell me more when you are ready."
    last = ""
    for line in case["history"]:
        if line.startswith("companion: "):
            last = line[11:]
    if [w.lower() for w in words(reply)] == [w.lower() for w in words(last)]:
        reply += " again"
    return reply


def build_remember(case):
    """One short note per name the message gives."""
    notes = []
    for word in names_in(case["message"]):
        note = "noted %s" % word
        if note not in notes:
            notes.append(note)
    return notes[:10]


def answer(path):
    """Answer one case file and return the output path."""
    with open(path, encoding="utf-8") as handle:
        case = json.load(handle)
    result = {
        "reply": build_reply(case),
        "remember": build_remember(case),
    }
    stem = os.path.basename(path)
    if stem.endswith(".in"):
        stem = stem[:-3]
    if os.path.dirname(path) == "/input":
        target = os.path.join("/output", stem + ".out")
    else:
        target = os.path.join(os.path.dirname(path), stem + ".out")
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(result, ensure_ascii=False) + "\n")
    return target


def main(argv):
    inputs = argv[1:] or sorted(glob.glob("/input/*.in"))
    for path in inputs:
        print("wrote %s" % answer(path))


if __name__ == "__main__":
    main(sys.argv)
