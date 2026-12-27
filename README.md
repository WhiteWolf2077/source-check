# Source check

Articles written with AI link to real pages. That doesn't mean the page says what the sentence says.

This opens every link in an article and checks. It marks the sentences like a spell checker does, with the reason next to them, before the article goes online.

![An example article with its sources checked](example.png)

`example.html` is that article, if you want to try it. It has four mistakes built in.

## What it looks for

Code decides what code can decide:

- the page or the whole site is gone, or the address leads to the front page now
- words stand in quotation marks, and they aren't on the page
- the link is called by a title, and the page is called something else
- the sentence has numbers in it, and none of them is on the page

For the rest, Claude Haiku reads the sentence and the matching parts of the page. It has to copy the words it relies on, and code looks them up on the page. If they aren't there, its answer doesn't count. When it says a source doesn't hold, Claude Sonnet reads more of the page before the author is told.

A page that refuses programs is left alone. If a sentence rests on such a page, the tool says that somebody should open it.

## How well it does

It ran over a company blog with 255 posts and 754 links to other sites. Everything it marked was then read next to its source, and next to the archived copy from the time of the post.

| It marked 69 places | |
|---|---|
| the source says something else, or nothing about it | 29 |
| dead links | 17 |
| links that open a different page now | 3 |
| the page has changed since the article was written | 10 |
| only worded loosely | 8 |
| false alarms | 2 |

So read its notes as "look here", not as a verdict. An old article can be right even though today's page doesn't have the words any more.

It also misses things. Six more sentences on that blog are wrong, and most of them state something without saying where it's from. The rules were written while reading this blog, so it may do worse on yours.

37 sentences rest on a page that refuses programs. The tool lists those, because somebody should open them.

An article takes about 20 seconds and costs about a cent. The most expensive one cost nine, because several of its sentences needed the second look.

## Run it

You need Python 3.11 or newer and [Claude Code](https://code.claude.com), signed in or with `ANTHROPIC_API_KEY` set.

    pip install -r requirements.txt
    python check.py https://example.com/article     # in the terminal
    uvicorn app:app                                 # or as a page on http://127.0.0.1:8000
    python test_check.py                            # the cases that went wrong once

Paste an address, or the draft itself with its links.

It asks each site's robots.txt first, sends one request at a time to a site, waits as long as the site asks for, and doesn't open addresses inside your own network. It has no login. Put one in front of it before other people can reach it.
