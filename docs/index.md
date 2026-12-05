---
title: "Build your own web server in Python"
description: "How a web server works, built from scratch in Python: reading HTTP requests, writing responses, routing, templates, an async server, sessions and logins, explained simply."
---

# PyWeb: Build Your Own Web Server in Python

Every time you visit a website, your browser sends a letter to a
computer called a server, and the server sends a reply. PyWeb is that
server, built from scratch so you can see how each part works, like
the post office that sorts the letters and writes the replies.

## What You'll Learn

- How a browser's request is written down as plain text, and how a server reads it.
- How a server writes a reply with a status code, headers and a body.
- How a router sends each web address to the function that answers it.
- How templates fill the blanks in a page with real data.
- How one server can look after many visitors at once.
- How logins, cookies and sessions keep a website's visitors safe.

## Where to Start

1. Build one yourself first: the [step-by-step tutorial](tutorial.md)
   has you write a tiny web server, with routing and a 404 page, in
   about 80 lines of plain Python.
2. Then read [Requests](concepts/requests.md) to see how a server reads
   the letter a browser sends.
3. After that, follow the menu in order. Each page builds on the one
   before.

## Install

You need Python 3.14 or newer. Install PyWeb with pip, Python's tool for
installing packages, which comes with Python:

```bash
pip install fromscratch-pyweb
```

Then start the demo server with the `pyweb --async` command, visit
http://127.0.0.1:8000 in your browser, and press Ctrl-C to stop it.

Or get the whole series at once with `pip install fromscratch-pystack`.
To read the code or run the tests, clone it from
[GitHub](https://github.com/robcox2910/pyweb) and install
[uv](https://docs.astral.sh/uv/getting-started/installation/), then run
`uv sync --all-extras` and `uv run pytest`.

## The Post Office of the Internet

Your browser's **letter** says: "Please send me the page at this
address." The **server** reads the letter, finds the right page, and
sends back a **reply**.

That's a **web server** -- a post office that receives letters
(requests) and sends back replies (responses). The rules for writing
these letters are called HTTP (HyperText Transfer Protocol).

```
Your Browser                    Web Server
    │                               │
    ├── "GET /about" ──────────────►│
    │   (the request)               │
    │                               ├── Find the right page
    │                               │
    │◄─────────── "<html>..." ──────┤
    │   (the response)              │
    │                               │
```

## What's in a Request?

Every request has three parts, just like a real letter:

1. **The method** -- what you want to do (GET = "show me", POST = "here's some data")
2. **The path** -- which page you want (`/about`, `/api/scores`)
3. **The headers** -- extra info (what language you speak, what browser you use)

```
GET /about HTTP/1.1
Host: example.com
Accept: text/html
```

## What's in a Response?

The server's reply also has three parts:

1. **The status code** -- did it work? (200 = yes, 404 = page not found)
2. **The headers** -- info about the reply (content type, length)
3. **The body** -- the actual content (HTML, JSON, an image)

```
HTTP/1.1 200 OK
Content-Type: text/html

<html><body>Hello!</body></html>
```

## Our Building Blocks

| Concept | Analogy | What It Does |
|---------|---------|-------------|
| **Request** | The incoming letter | Parsed from raw HTTP text |
| **Response** | The reply letter | Built and sent back |
| **Router** | The mailroom | Matches paths to handlers |
| **Handler** | The person who writes the reply | A function that builds a response |
| **Template** | A form letter with blanks | HTML with `{{ name }}` placeholders |
| **Server** | The post office | Listens for connections |

## Part 1: A Simple Web Server

Part 1 builds a simple web server that serves one visitor at a time.
Read these in order:

1. [Requests](concepts/requests.md) -- reading the incoming letter
2. [Responses](concepts/responses.md) -- writing the reply
3. [Routing](concepts/routing.md) -- the mailroom
4. [Templates](concepts/templates.md) -- form letters with blanks
5. [Server](concepts/server.md) -- the post office itself

## Part 2: A Busy Restaurant

One waiter serving one table at a time gets slow. In Part 2 the server
becomes a busy restaurant: one shopkeeper (PyNet's event loop) looks
after many customers at once. Read these in order:

1. [Async Server](concepts/async-server.md) -- opening the restaurant
2. [Keep-Alive](concepts/keep-alive.md) -- customers who stay for more than one order
3. [Limits and Timeouts](concepts/limits-and-timeouts.md) -- polite rules for everyone
4. [Handlers and Threads](concepts/handlers-and-threads.md) -- the slow kitchen job
5. [Middleware](concepts/middleware.md) -- passing the parcel
6. [Testing Apps](concepts/testing-apps.md) -- practising without customers
7. [Server-Sent Events](concepts/server-sent-events.md) -- the radio station
8. [WebSockets in PyWeb](concepts/websockets-in-pyweb.md) -- the phone line
9. [Escaping](concepts/escaping.md) -- keeping tricks out of the page
10. [Caching](concepts/caching.md) -- remembering the answer
11. [Passwords](concepts/passwords.md) -- keeping secrets secret
12. [Cookies and Sessions](concepts/cookies-and-sessions.md) -- the wristband
13. [CSRF](concepts/csrf.md) -- the forged permission slip
14. [Roles](concepts/roles.md) -- backstage passes

Try the runnable programs in `examples/`: `async_hello.py`,
`sse_clock.py`, `ws_echo_page.py` and `login_demo.py`.

This project is part of the [From scratch in Python](https://robcox2910.github.io/) series.
