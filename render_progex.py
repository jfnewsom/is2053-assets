"""render_progex.py - IS2053 ProgEx assignment sheets.

Usage:
    python3 render_progex.py pages/progex/json/progex-2-1.json
    -> writes pages/progex/progex-2-1.html

One page per ProgEx, because each is its own Canvas item. Uses the same
components.py renderers and labs.css as the lab and BookEx sheets. Every
output block in the JSON was captured from a run of the solution in
is2053-code/ProgEx.
"""
import json
import os
import sys

import components as C
import render_lab_tabbed as T


def header_template(meta, comments):
    """Return the starting code, with one comment marking each step."""
    top = (f'"""\nProgEx {meta["number"]}: {meta["title"]}\n\n'
           'Student Name:\nUTSA ID:\nSection:\n"""\n')
    if meta["chapter"] < 2:
        lines = comments.get("main") or ["Type your line below"]
        body = "".join(f"\n# {text}\n\n" for text in lines)
        return top + body.rstrip() + "\n"
    number = 0
    for text in comments.get("top", []):
        number += 1
        top += f"\n\n# {number}. {text}\n"
    top += '\n\ndef main():\n    """Run the program."""\n'
    steps = []
    for text in comments.get("main", []):
        number += 1
        steps.append(f"    # {number}. {text}\n")
    return top + "\n".join(steps) + "\n\nif __name__ == '__main__':\n    main()\n"


def getting_started(data):
    """Return the numbered first moves for a new student."""
    meta = data["meta"]
    number = meta["number"]
    name = f"progex-{number.replace('.', '-')}.py"
    asks = any(test.get("inputs") for test in data["tests"])
    run = ("Click the <strong>Run</strong> &#9654; button, "
           + ("answer the prompts, " if asks else "")
           + "and compare with the test run.")
    items = [
        f"In your course folder, open <code>code/progex/ch{meta['chapter']:02d}"
        "</code>. Make the folders if you don't have them.",
        f"In VS Code, choose <strong>File &gt; New File</strong> and save it "
        f"there as <code>{name}</code>.",
        "Copy the starting code below, paste it in, and add your name, ID, "
        "and section.",
        ("Work down the comments one at a time. The Steps below give "
         "the details."),
        run,
    ]
    if number == "1.1":
        items[0] = ("In VS Code, choose <strong>File &gt; Open Folder</strong> "
                    "and open <code>code/progex/ch01</code>. Make the folders "
                    "if you don't have them.")
        items[1] = ("Choose <strong>File &gt; New File</strong>, then "
                    f"<strong>File &gt; Save</strong>, and name it "
                    f"<code>{name}</code>. The <code>.py</code> on the end "
                    "tells VS Code it's Python.")
        items[3] = "Type your line under the comment, then save."
    return h3("Getting Started") + C.render_instructions({"items": items})


def h3(label):
    return f'    <div class="lc-h3 lc-h3--yellow">{label}</div>\n'


def overview_body(data):
    meta, example = data["meta"], data["example"]
    files = ", ".join(f"<code>{f}</code>" for f in meta["files"])
    body = C.render_videos(C.videos_for_chapter(meta["chapter"]))
    body += f'    <p>{data["intro"]}</p>\n'
    body += h3("What You'll Practice")
    body += f'    <p><code>{C.html_lib.escape(meta["concepts"])}</code></p>\n'
    body += h3("A Short Example")
    body += ('    <p>This is a different program that uses the same ideas. '
             'Read it, predict what it prints, then check.</p>\n')
    body += C.render_code_block({"code": example["code"]})
    entered = example.get("entered")
    label = ("Example output (entered: " + ", ".join(entered) + ")"
             if entered else "Example output")
    body += C.render_output_block({"output": example["output"],
                                   "label": label})
    if meta["chapter"] >= 2:
        body += ('    <p>The example skips <code>main()</code> to stay short. '
                 'Your program needs it.</p>\n')
    body += ("    <p><strong>Look at the code we gave you.</strong> What "
             "would you need to change to get it to accomplish the new task? "
             "It's okay to look at code and rework it to do new things.</p>\n")
    if data.get("bookRef"):
        body += h3("In the Book")
        body += f'    <p>For extra reference: {data["bookRef"]}.</p>\n'
    body += h3("Filename") + f"    <p>{files}</p>\n"
    return body


def build_body(data):
    meta, block = data["meta"], data.get("data")
    body = getting_started(data)
    body += h3("Start Your File")
    body += C.render_code_block(
        {"code": header_template(meta, data.get("comments", {}))})
    if block:
        body += h3("Your Data (copy and paste)")
        if block["type"] == "file":
            body += C.render_output_block({"output": block["content"],
                                           "label": block["label"]})
        else:
            body += C.render_code_block({"code": block["content"]})
    body += h3("Steps")
    steps = list(data["steps"])
    if meta["chapter"] >= 2:
        steps.insert(0, "Fill in the header. Put your program inside "
                        "<code>main()</code>.")
    body += C.render_instructions({"items": steps})
    return body


def test_body(data):
    body = ('    <p>Enter exactly what each test run shows and compare every '
            'character, including spaces and punctuation. CodeGrade checks '
            'the full output.</p>\n')
    for i, test in enumerate(data["tests"], 1):
        label = test.get("label", f"Test run {i}" if len(data["tests"]) > 1
                         else "Expected output")
        body += C.render_output_block({"output": test["output"],
                                       "label": label})
    return body


def render(data, path):
    meta = data["meta"]
    number = meta["number"]
    checklist = {
        "beforeYouSubmit": [
            "Your name, ID, and section are in the header",
            "Every test run matches",
            "No style errors in the VS Code Problems panel",
            "Submitted to CodeGrade through Canvas: "
            + ", ".join(meta["files"]),
        ],
        "scopeReminder": f"Use what the book covers through Chapter "
                         f"{meta['chapter']}. Anything outside that toolbox "
                         f"isn't needed.",
    }
    need_help = {"ifYouGetStuck": [
        "Run your program after every step or two",
        "Compare your output with the test run one character at a time",
        "Submit to CodeGrade early and often to get feedback",
        "Ask in the course Discord and describe the error without posting "
        "your code",
    ]}
    videos = C.videos_for_chapter(meta["chapter"])
    finish = T.inner(C.render_final_checklist(checklist))
    help_card = T.inner(C.render_need_help(
        need_help, max(1, meta["chapter"] // 2), videos))
    finish += T.cards_row([(T.icon("info"), "Need Help?", help_card)])

    def head(title):
        return T.header("PROGEX", number, title)

    tabs = [
        ("start", "Start", "path", head(meta["title"]), overview_body(data)),
        ("build", "Build", "path", head("Build It"), build_body(data)),
        ("test", "Test", "path", head("Test It"), test_body(data)),
        ("finish", "Finish", "path", head("Before You Submit"), finish),
    ]
    html = T.page(data, tabs)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  Rendered -> {path}")


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 render_progex.py pages/progex/json/x.json")
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    folder = os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[1])))
    render(data, os.path.join(folder, data["meta"]["id"] + ".html"))


if __name__ == "__main__":
    main()
