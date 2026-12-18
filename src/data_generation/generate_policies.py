"""Generate synthetic insurance policy PDFs (policy1.pdf ... policy6.pdf).

The layout mimics the reference ``Policy.pdf`` (coloured title banner,
numbered sections, blue table headers).

Usage (local):
    python src/data_generation/generate_policies.py --output ./build/pdf

Usage (Databricks job task, writes straight into the UC volume):
    python generate_policies.py --output /Volumes/insurance/rag/raw
"""

import argparse
import inspect
import os
import sys

# `__file__` is not defined when Databricks runs a spark_python_task (the file is exec'd);
# the code object's filename still points to the script on the workspace.
HERE = os.path.dirname(os.path.abspath(inspect.currentframe().f_code.co_filename))
sys.path.insert(0, HERE)

from policy_content import POLICIES  # noqa: E402

CSS = """
@page { size: A4; margin: 22mm 18mm 20mm 18mm; }
body { font-family: Calibri, Arial, sans-serif; font-size: 10.5pt; color: #222; line-height: 1.35; }
.banner { display: inline-block; color: #fff; font-size: 24pt; font-weight: bold; padding: 10px 28px;
          margin: 10px 0 26px 0; box-shadow: 3px 3px 0 #bbb; line-height: 1.15; }
.insurer { font-size: 9pt; color: #555; margin-bottom: 18px; }
h2 { font-size: 12pt; margin: 18px 0 6px 0; }
h3 { font-size: 10.5pt; margin: 10px 0 4px 18px; font-weight: normal; text-decoration: underline; }
h4 { font-size: 10.5pt; margin: 8px 0 4px 36px; font-weight: normal; font-style: italic; }
p { margin: 3px 0 6px 18px; text-align: justify; }
ul, ol { margin: 2px 0 8px 18px; }
li { margin-bottom: 3px; text-align: justify; }
table { border-collapse: collapse; width: 94%; margin: 6px 0 12px 18px; font-size: 9.5pt; }
th { background: #1f9bd7; color: #fff; text-align: left; padding: 4px 6px; border: 1px solid #1f9bd7; }
td { border: 1px solid #999; padding: 3px 6px; vertical-align: top; }
.footer { margin-top: 30px; font-size: 8pt; color: #777; border-top: 1px solid #ccc; padding-top: 6px; }
"""


def render_blocks(blocks, num_prefix, depth):
    out = []
    sub = 0
    for block in blocks:
        kind = block[0]
        if kind == "p":
            out.append(f"<p>{block[1]}</p>")
        elif kind == "ul":
            out.append("<ul>" + "".join(f"<li>{i}</li>" for i in block[1]) + "</ul>")
        elif kind == "ol":
            out.append('<ol type="I">' + "".join(f"<li>{i}</li>" for i in block[1]) + "</ol>")
        elif kind == "table":
            _, headers, rows, caption = block
            cap = f"<caption>{caption}</caption>" if caption else ""
            head = "".join(f"<th>{h}</th>" for h in headers)
            body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
            out.append(f"<table>{cap}<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
        elif kind == "section":
            sub += 1
            number = f"{num_prefix}.{sub}"
            tag = "h3" if depth == 1 else "h4"
            out.append(f"<{tag}>{number}. {block[1]}</{tag}>")
            out.append(render_blocks(block[2], number, depth + 1))
    return "\n".join(out)


def render_policy(policy):
    from policy_content import general_conditions, preamble, schedule

    sections = [preamble(policy), schedule(policy), *policy["sections"], general_conditions(policy)]
    body = []
    for i, (_, title, blocks) in enumerate(sections, start=1):
        body.append(f"<h2>{i}. {title}</h2>")
        body.append(render_blocks(blocks, str(i), 1))

    line1, line2 = policy["title"]
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{policy['product']}</title><style>{CSS}</style></head>
<body>
<div class="banner" style="background:{policy['color']}">{line1}<br/>{line2}</div>
<div class="insurer">{policy['insurer']} &middot; {policy['address']} &middot; UIN {policy['uin']}</div>
{''.join(body)}
<div class="footer">{policy['product']} &middot; Policy wording &middot; Fictitious document generated for
demonstration purposes only. {policy['insurer']} is a fictitious company.</div>
</body></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="Output folder for the PDFs (local path or /Volumes/...)")
    parser.add_argument("--html-only", action="store_true", help="Only write the HTML sources")
    args, _ = parser.parse_known_args()

    os.makedirs(args.output, exist_ok=True)
    for policy in POLICIES:
        html_doc = render_policy(policy)
        if args.html_only:
            path = os.path.join(args.output, f"{policy['file']}.html")
            with open(path, "w", encoding="utf-8") as f:
                f.write(html_doc)
        else:
            import plutoprint

            path = os.path.join(args.output, f"{policy['file']}.pdf")
            # Write to a local temp file first: UC volumes do not support random writes.
            tmp = os.path.join(os.environ.get("TMPDIR", os.environ.get("TEMP", "/tmp")), f"{policy['file']}.pdf")
            book = plutoprint.Book(plutoprint.PAGE_SIZE_A4)
            book.load_html(html_doc)
            book.write_to_pdf(tmp)
            with open(tmp, "rb") as src, open(path, "wb") as dst:
                dst.write(src.read())
        print(f"written {path}")


if __name__ == "__main__":
    main()
