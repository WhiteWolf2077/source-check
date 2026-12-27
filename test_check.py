"""Every case here went wrong once on a real article. Run: python test_check.py"""
import time

import pymupdf

import check
from check import article, guard, home, leans, missing, numbers, on_page, quotations, shows, verdict

# an article ABOUT 404 pages is not a missing page
assert missing("404 - Page not found") and missing("Page not found | Example") and missing("This page doesn't exist")
assert not missing("AI Search Sends Users to 404 Pages Nearly 3X More Than Google") and not missing("How to Fix 404 Errors")

# a statistic whose address leads to the front page is lost; a tool that moved to its own domain is not
assert home("https://www.example.com/link-statistics/", "https://example.com/") and not home("https://example.com/tool/", "https://tool.com/en")

# the text between two quoted words is not a quotation, and neither is the author's own example
assert quotations('Google says links are fine "as long as the content is high quality."') == ["as long as the content is high quality."]
assert quotations('writing about "Apple," the engine knows whether you mean the fruit or the firm by words like "iPhone"') == []
assert quotations('Outline the next steps, such as, "Once signed, we send a questionnaire and schedule our call."') == []

# numbers that carry a claim; not years, not "5 ways"
assert numbers("In 2024, 84% of 1,023 agents used 5 ways to save $4,000") == ["84%", "1,023", "$4,000"]
assert not shows("2 billion", "used for 12 billion searches") and shows("2 billion", "more than 2 billion people") and shows("2 billion", "over 2bn users")
assert not shows("5%", "15% or 5.5%") and shows("$4,000", "about 4000 USD") and shows("84%", "84 percent of agents.")

assert leans(dict(sentence="According to HubSpot, automation saves time.", anchor="HubSpot")) == "named"
assert leans(dict(sentence="Google ignores these scores, as confirmed by its ranking guide.", anchor="ranking guide")) == "named"
assert leans(dict(sentence="It rests on three pillars explained in this guide.", anchor="guide")) == "named"
assert leans(dict(sentence="The Harvard review of bad poems shows how flat it sounds.", anchor="Harvard review")) == "named"
assert leans(dict(sentence="Try Ubersuggest for free.", anchor="Ubersuggest")) == ""
assert leans(dict(sentence="Dive deeper with this scientific research on metrics.", anchor="scientific research on metrics")) == "named"
assert on_page("a 50% increase in search visibility", "… achieved a 50% increase in search visibility in three months")
assert not on_page("any links intended to manipulate PageRank", "Link spam is the practice of creating links primarily to manipulate rankings")

# a model that agrees is overruled when the quoted words are not there
page = dict(state="ok", title="", text="Our focus on the quality of content, rather than how content is produced, is a useful guide. " * 9)
said = dict(sentence='As Google states, AI is fine "as long as the content is high quality."', url="", anchor="", par="")
yes = dict(verdict="says_it", quote="Our focus on the quality of content", why="")
assert verdict(said, page, yes)[0] == "fix"
assert verdict(dict(said, sentence="According to Google, quality counts."), page, yes)[0] == "holds"
assert verdict(dict(said, sentence="According to Google, quality counts."), page, dict(yes, quote="quality is all that ever counts here"))[0] == "look"

# paragraphs in order, own links left out, the right sentence for each link
html = b"""<html><h1>T</h1><nav><a href="https://x.org">menu</a></nav><div><p>First one. According to <a href="https://a.org/r">A</a>, 5% did. Last.</p>
<ul><li>See <a href="/own">ours</a> and <a href="https://b.org">B</a>.</li></ul><p>""" + b"Long text. " * 30 + b"</p></div></html>"
title, blocks, links = article(html, "https://www.example.com/post")
assert title == "T" and [l["url"] for l in links] == ["https://a.org/r", "https://b.org"], links
assert links[0]["sentence"] == "According to A, 5% did." and blocks[0]["links"] == [0]

# nobody gets to read our own network through this
for bad in ("http://127.0.0.1/", "http://169.254.169.254/latest", "http://[::1]/", "file:///etc/passwd", "http://localhost:8000/"):
    try:
        guard(bad)
    except ValueError:
        continue
    raise AssertionError(bad)
# a number that stands in the paper and not in its abstract; and arXiv asks for 15 seconds between two requests
paper = pymupdf.open()
paper.new_page().insert_text((50, 50), "81% of 269 constraints are preserved")
web = {"/robots.txt": b"User-agent: *\nCrawl-delay: 1", "/abs/1": b"<title>[1] A paper</title>" + b"Abstract. " * 80, "/pdf/1": paper.tobytes()}
real, check.get, t0 = check.get, lambda url, *a: (web[url[len("https://arxiv.org"):]], url), time.time()
assert "81% of 269" in check.read("https://arxiv.org/abs/1")["text"] and time.time() - t0 >= 1
check.get = real

# a paper linked under the wrong number
physics = dict(state="ok", title="[1706.03763] The higher spin Laplace operator in several vector variables", text="Abstract. " * 80)
named = dict(sentence="The paper Attention Is All You Need describes the design.", anchor="Attention Is All You Need", url="", par="")
assert verdict(named, physics, dict(verdict="pointer", quote="", why=""))[0] == "look"
assert verdict(named, dict(physics, title="[1706.03762] Attention Is All You Need"), dict(verdict="pointer", quote="", why=""))[0] == "pointer"
print("all good")
