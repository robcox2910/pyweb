---
title: "Build your own web server in Python, step by step"
description: "A hands-on tutorial: build a tiny web server in about 80 lines of plain Python that reads HTTP requests, routes paths to handlers and writes proper responses, with a 404."
---

# Build your own web server, step by step

In this tutorial you'll write a tiny web server from nothing, in about 80
lines of plain Python. There's nothing to install: you need Python 3.10
or newer and a text editor, and the only module you'll import is
`socket`, which comes with Python.

Think of the post office from the [home page](index.md). A browser sends
the server a letter (the request) saying which page it wants. The server
reads the letter, works out who should answer it, and sends back a reply
(the response). Your server will do all three jobs.

A request and a response are both just text, sent as bytes. So the
heart of your server is one function
that takes the bytes of a request and returns the bytes of a response.
You can test that function by typing requests in by hand, with no
network at all. Only the very last step plugs it into a real socket so
your browser can visit it.

Make a new file called `tiny_web.py` and build it up as you go.

## Step 1: Read the Letter

This is what a browser sends when it asks for the `/about` page:

```text
GET /about HTTP/1.1
Host: example.com
Accept: text/html
```

The first line is the request line: the method (`GET` means "show me"),
the path, and the version of HTTP. After it come the headers, one per
line, each a name and a value with a colon between them. A blank line
marks the end of the headers.

In HTTP, every line ends with two characters: a carriage return and a
line feed, written `\r\n` in Python. So the blank line at the end is
really `\r\n\r\n`. That's the pattern you'll look for.

Your first function turns those bytes into a dictionary. Header names
don't care about capital letters in HTTP (`Host` and `host` mean the same
thing), so it stores them in lowercase to make looking them up easier:

```python
def parse_request(raw):
    """Split the raw bytes of a request into its method, path and headers."""
    head = raw.decode("utf-8").split("\r\n\r\n", 1)[0]
    request_line, *header_lines = head.split("\r\n")
    method, path, version = request_line.split(" ")
    headers = {}
    for line in header_lines:
        name, value = line.split(":", 1)
        headers[name.strip().lower()] = value.strip()
    return {"method": method, "path": path, "version": version, "headers": headers}
```

If the request line doesn't have exactly three parts, or a header has no
colon, one of those `split` lines raises a `ValueError`. You'll catch
that in step 3.

Try it:

```python
request = parse_request(b"GET /about HTTP/1.1\r\nHost: example.com\r\nAccept: text/html\r\n\r\n")
print(request["method"], request["path"])
print(request["headers"])
```

```text
GET /about
{'host': 'example.com', 'accept': 'text/html'}
```

## Step 2: Write the Reply

A response looks a lot like a request. The first line is the status
line: the HTTP version, a status code and a few words saying what the
code means. Then come the headers, a blank line, and the body, which is
the page itself.

Your server sends three headers. `Content-Type` says the body is HTML.
`Content-Length` says how many bytes the body has, so the browser knows
when it has the whole thing. `Connection: close` warns the browser that
the server will hang up after this one reply.

Notice that the length is measured after turning the body into bytes. A
letter like `é` takes two bytes in UTF-8, so counting characters instead
would give the wrong answer.

First, a dictionary of the words that go with each status code. Put it
near the top of your file, just under the imports:

```python
REASONS = {200: "OK", 400: "Bad Request", 404: "Not Found"}
```

Then the function that builds the reply:

```python
def make_response(status, body):
    """Wrap a body in a status line and headers, ready to send."""
    body_bytes = body.encode("utf-8")
    head = (
        f"HTTP/1.1 {status} {REASONS[status]}\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(body_bytes)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    )
    return head.encode("utf-8") + body_bytes
```

Try it. Printing the bytes shows exactly what the browser will get,
`\r\n`s and all:

```python
print(make_response(200, "Hi!"))
```

```text
b'HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: 3\r\nConnection: close\r\n\r\nHi!'
```

## Step 3: The Mailroom

Now the server needs to decide who answers each letter. In a big office
the mailroom sorts letters by room number. Your server sorts requests by
path.

Each page gets its own handler, a function that takes the request and
returns a status code and a body. The `hello` handler reads one of the
headers to find out which browser is asking. A dictionary called
`ROUTES` maps each path to its handler, so adding a page means writing
a handler and adding one line to `ROUTES`.

`handle` puts everything together. It reads the request, looks the path
up in `ROUTES` and asks the handler for a reply. If nobody lives at that
path, it sends a 404. If the request couldn't be read at all, it sends a
400, so a garbled letter gets a polite answer and the server carries
on.

```python
def home(request):
    """Answer the front page."""
    return 200, "<h1>Welcome to my tiny server!</h1>"


def hello(request):
    """Say hello to whichever browser is asking."""
    browser = request["headers"].get("user-agent", "stranger")
    return 200, f"<p>Hello, {browser}!</p>"


ROUTES = {"/": home, "/hello": hello}


def handle(raw):
    """Turn the raw bytes of one request into the raw bytes of its response."""
    try:
        request = parse_request(raw)
    except ValueError:
        return make_response(400, "<h1>400: I couldn't read that request</h1>")
    handler = ROUTES.get(request["path"])
    if handler is None:
        return make_response(404, f"<h1>404: nothing lives at {request['path']}</h1>")
    status, body = handler(request)
    return make_response(status, body)
```

Try it with three paths and one request that makes no sense:

```python
for path in ["/", "/hello", "/secret"]:
    response = handle(f"GET {path} HTTP/1.1\r\n\r\n".encode())
    print(path, "->", response.split(b"\r\n")[0].decode())
print(handle(b"hello there\r\n\r\n").split(b"\r\n")[0].decode())
```

```text
/ -> HTTP/1.1 200 OK
/hello -> HTTP/1.1 200 OK
/secret -> HTTP/1.1 404 Not Found
HTTP/1.1 400 Bad Request
```

## Step 4: Open the Door

So far no browser can reach your server. To fix that you need a socket,
which is like the letterbox in the post office door. Add `import socket`
at the very top of your file.

A browser might send its request in more than one piece, so
`read_request` keeps reading until it sees the blank line that ends the
head. (Your server only answers `GET` requests, which don't have a body,
so it stops there.)

```python
def read_request(conn):
    """Read from a connection until the blank line that ends the request's head."""
    raw = b""
    while b"\r\n\r\n" not in raw:
        chunk = conn.recv(1024)
        if not chunk:
            break
        raw += chunk
    return raw
```

`serve` opens the door and looks after one visitor at a time:

1. `bind` claims a port on `127.0.0.1`, which is the address meaning
   "this computer". Only programs on your own computer can reach it.
2. `listen` starts waiting, and `accept` hands over the next connection.
3. It reads the request, prints its first line so you can watch, and
   sends back whatever `handle` says.
4. Then it closes the connection and goes back to step 2.

`SO_REUSEADDR` lets you stop
and restart the server straight away, without waiting for the operating
system to let go of the port. And `settimeout(5)` stops one quiet
visitor from blocking everyone else: browsers sometimes open a spare
connection and send nothing on it. If a visitor stays quiet for five
seconds, or the connection breaks, the socket raises an `OSError` and the
server moves on to the next visitor.

```python
def serve(port=8000):
    """Answer browsers on a real port, one at a time, until you press Ctrl+C."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("127.0.0.1", port))
        server.listen()
        print(f"Serving on http://127.0.0.1:{port}/ (press Ctrl+C to stop)")
        while True:
            conn, _ = server.accept()
            with conn:
                conn.settimeout(5)
                try:
                    raw = read_request(conn)
                    print(raw.split(b"\r\n", 1)[0].decode("utf-8", "replace"))
                    conn.sendall(handle(raw))
                except OSError:
                    pass  # The browser hung up or went quiet, so move on.
```

## The Whole Program

Here's everything together. The demo at the bottom doesn't start the
server. It hands `handle` four requests typed out by hand and prints
each reply, so it prints the same thing every time. The `\r\n`s are
swapped for ordinary line breaks to make the replies easier to read.
Save it as `tiny_web.py` and run `python tiny_web.py`:

<!-- tutorial:program:start -->
```python
import socket
import sys

REASONS = {200: "OK", 400: "Bad Request", 404: "Not Found"}


def parse_request(raw):
    """Split the raw bytes of a request into its method, path and headers."""
    head = raw.decode("utf-8").split("\r\n\r\n", 1)[0]
    request_line, *header_lines = head.split("\r\n")
    method, path, version = request_line.split(" ")
    headers = {}
    for line in header_lines:
        name, value = line.split(":", 1)
        headers[name.strip().lower()] = value.strip()
    return {"method": method, "path": path, "version": version, "headers": headers}


def make_response(status, body):
    """Wrap a body in a status line and headers, ready to send."""
    body_bytes = body.encode("utf-8")
    head = (
        f"HTTP/1.1 {status} {REASONS[status]}\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(body_bytes)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    )
    return head.encode("utf-8") + body_bytes


def home(request):
    """Answer the front page."""
    return 200, "<h1>Welcome to my tiny server!</h1>"


def hello(request):
    """Say hello to whichever browser is asking."""
    browser = request["headers"].get("user-agent", "stranger")
    return 200, f"<p>Hello, {browser}!</p>"


ROUTES = {"/": home, "/hello": hello}


def handle(raw):
    """Turn the raw bytes of one request into the raw bytes of its response."""
    try:
        request = parse_request(raw)
    except ValueError:
        return make_response(400, "<h1>400: I couldn't read that request</h1>")
    handler = ROUTES.get(request["path"])
    if handler is None:
        return make_response(404, f"<h1>404: nothing lives at {request['path']}</h1>")
    status, body = handler(request)
    return make_response(status, body)


def read_request(conn):
    """Read from a connection until the blank line that ends the request's head."""
    raw = b""
    while b"\r\n\r\n" not in raw:
        chunk = conn.recv(1024)
        if not chunk:
            break
        raw += chunk
    return raw


def serve(port=8000):
    """Answer browsers on a real port, one at a time, until you press Ctrl+C."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("127.0.0.1", port))
        server.listen()
        print(f"Serving on http://127.0.0.1:{port}/ (press Ctrl+C to stop)")
        while True:
            conn, _ = server.accept()
            with conn:
                conn.settimeout(5)
                try:
                    raw = read_request(conn)
                    print(raw.split(b"\r\n", 1)[0].decode("utf-8", "replace"))
                    conn.sendall(handle(raw))
                except OSError:
                    pass  # The browser hung up or went quiet, so move on.


if __name__ == "__main__":
    if "--serve" in sys.argv:
        serve()
    else:
        requests = [
            b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n",
            b"GET /hello HTTP/1.1\r\nHost: localhost\r\nUser-Agent: Pip's Browser\r\n\r\n",
            b"GET /secret HTTP/1.1\r\nHost: localhost\r\n\r\n",
            b"hello there\r\n\r\n",
        ]
        for raw in requests:
            print(handle(raw).decode("utf-8").replace("\r\n", "\n"))
            print()
        print("To try it in a browser, run: python tiny_web.py --serve")
```
<!-- tutorial:program:end -->

<!-- tutorial:output:start -->
```text
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 35
Connection: close

<h1>Welcome to my tiny server!</h1>

HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 28
Connection: close

<p>Hello, Pip's Browser!</p>

HTTP/1.1 404 Not Found
Content-Type: text/html; charset=utf-8
Content-Length: 38
Connection: close

<h1>404: nothing lives at /secret</h1>

HTTP/1.1 400 Bad Request
Content-Type: text/html; charset=utf-8
Content-Length: 42
Connection: close

<h1>400: I couldn't read that request</h1>

To try it in a browser, run: python tiny_web.py --serve
```
<!-- tutorial:output:end -->

Every reply has a status line, its headers, a blank line and a body, and
each `Content-Length` matches its body exactly. The front page and the
hello page got a 200, `/secret` got a 404 because nothing in `ROUTES`
lives there, and the nonsense request got a 400.

Now run `python tiny_web.py --serve` and open
<http://127.0.0.1:8000/> in your browser. Then try
<http://127.0.0.1:8000/hello> to see what your browser calls itself, and
a made-up path to see your 404. Each request's first line appears in
the terminal as it arrives. You may see the browser ask for
`/favicon.ico` too, which is the little picture it shows in the tab.
Your server doesn't have one, so it says 404. Press Ctrl+C when you've
finished.

## Make It Better

Your server works, but it has some gaps that real servers have to fill.
PyWeb, the full project these docs describe, shows how to fill several
of them:

- Escape what visitors send. The hello page pastes the `User-Agent`
  header straight into the HTML, and a visitor can put anything they
  like in that header, `<script>` tags included. See
  [escaping](concepts/escaping.md).
- Understand more of the request. Your server treats `/hello?name=Pip`
  as a different path from `/hello` and never reads a body. PyWeb splits
  off the query string and keeps the body. See
  [requests](concepts/requests.md).
- Route by method too, with blanks in the path. PyWeb's router matches
  the method as well as the path, answers 405 when only the method is
  wrong, and lets a route like `/users/<id>` match `/users/42`. See
  [routing](concepts/routing.md).
- Keep the connection open. Your server hangs up after every reply.
  HTTP/1.1 browsers would rather send their next request down the same
  connection. See [keep-alive](concepts/keep-alive.md).
- Set limits. Someone could send you a request head that never ends.
  PyWeb refuses requests that are too big and closes connections that
  stall. See [limits and timeouts](concepts/limits-and-timeouts.md).
- Serve many visitors at once. Yours looks after one at a time. See
  [the async server](concepts/async-server.md).

Or install PyWeb and compare it with yours: `pip install fromscratch-pyweb`.

<!-- series:next-tutorial:start -->
## What's Next

Want to go deeper? The [PyWeb docs](index.md) explain every idea from this tutorial in more detail and show what the full project can do.

Next tutorial: [PyGit](https://robcox2910.github.io/pygit/tutorial/): you'll build a tiny Git that fingerprints your files, makes commits, shows the history and brings back old versions.

Or pick any other tutorial from the [Build It Yourself](https://robcox2910.github.io/tutorials/) page. Each one stands on its own, so you can start wherever you like.
<!-- series:next-tutorial:end -->
