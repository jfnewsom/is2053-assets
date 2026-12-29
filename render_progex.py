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


def header_template(meta):
    """Return the starting code students copy for a new ProgEx file."""
    top = (f'"""\nProgEx {meta["number"]}: {meta["title"]}\n\n'
           'Student Name:\nUTSA ID:\nSection:\n"""\n')
    if meta["chapter"] < 2:
        return top
    return (top + '\n\ndef main():\n    """Run the program."""\n\n\n'
            "if __name__ == '__main__':\n    main()\n")


def card(color, title, sub, body):
    return (C.card_open(color) + C.topper(title, sub) + C.panel_open()
            + body + C.panel_close() + C.card_close())


def h3(label):
    return f'    <div class="lc-h3 lc-h3--yellow">{label}</div>\n'


def overview_card(data):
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
    if data.get("bookRef"):
        body += h3("In the Book")
        body += f'    <p>For extra reference: {data["bookRef"]}.</p>\n'
    body += h3("Filename") + f"    <p>{files}</p>\n"
    return (C.card_open("blue")
            + C.topper_with_badge("PROGEX", meta["number"], meta["title"],
                                  f'Chapter {meta["chapter"]}')
            + C.panel_open() + body + C.panel_close() + C.card_close())


def build_card(data):
    meta, block = data["meta"], data.get("data")
    body = h3("Start Your File")
    body += C.render_code_block({"code": header_template(meta)})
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
    return card("green", "Build It", "Step by step", body)


def test_card(data):
    body = ('    <p>Enter exactly what each test run shows and compare every '
            'character, including spaces and punctuation. CodeGrade checks '
            'the full output.</p>\n')
    for i, test in enumerate(data["tests"], 1):
        label = test.get("label", f"Test run {i}" if len(data["tests"]) > 1
                         else "Expected output")
        body += C.render_output_block({"output": test["output"],
                                       "label": label})
    return card("orange", "Test It", "Match it exactly", body)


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
    html = C.html_head(f"ProgEx {number}: {meta['title']} | IS2053")
    html += overview_card(data) + build_card(data) + test_card(data)
    html += C.render_final_checklist(checklist)
    html += C.render_need_help(need_help, max(1, meta["chapter"] // 2),
                               C.videos_for_chapter(meta["chapter"]))
    html += C.html_foot()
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
