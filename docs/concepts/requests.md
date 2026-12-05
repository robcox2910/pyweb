---
title: "Requests: reading the incoming letter"
description: "How a web server reads an HTTP request: the request line, headers, body and query string, and how PyWeb parses them."
---

# Requests

## The Incoming Letter

Every time your browser visits a website, it sends a **letter** to the
server. This letter is called an HTTP **request**. HTTP (HyperText
Transfer Protocol) is the set of rules browsers and servers agree on, so
they can understand each other's letters. Just like a real
letter, it has three parts:

### 1. The Request Line (the Envelope)

The very first line tells the server what you want:

```
GET /about HTTP/1.1
```

- **GET** -- the method (what you want to do)
- **/about** -- the path (which page you want)
- **HTTP/1.1** -- the version (which "language" to speak)

### 2. The Headers (the Sticky Notes)

After the first line come the **headers** -- extra notes attached to
the letter:

```
Host: example.com
Accept: text/html
User-Agent: Mozilla/5.0
```

Each header is a name and a value, separated by a colon. They tell
the server things like "I'm a browser" or "I prefer HTML."

### 3. The Body (the Letter Inside)

Some requests carry data -- like a form you filled out. The body comes
after a blank line:

```
POST /login HTTP/1.1
Host: example.com
Content-Type: application/json

{"username": "alice", "password": "secret"}
```

This body is written in JSON (JavaScript Object Notation), a simple text
format for data that looks a lot like a Python dictionary.

GET requests usually have no body. POST requests usually do.

## Query Parameters

Sometimes you put extra info right in the URL:

```
GET /search?q=pokemon&page=2 HTTP/1.1
```

The `?q=pokemon&page=2` part is the **query string**. PyWeb parses
it into a dictionary: `{"q": "pokemon", "page": "2"}`.

## How PyWeb Parses a Request

```python
from pyweb.request import parse_request

raw = "GET /search?q=pokemon HTTP/1.1\r\nHost: example.com\r\n\r\n"
request = parse_request(raw)

print(request.method)
print(request.path)
print(request.headers)
print(request.query_params)
print(repr(request.body))
```

Output:

```
GET
/search
{'Host': 'example.com'}
{'q': 'pokemon'}
''
```

The body is an empty string because a GET request has nothing inside
the envelope.

## What We Test

- GET, POST, PUT, DELETE methods parse correctly.
- Headers are parsed as name-value pairs.
- POST bodies are captured.
- Query strings are split into parameters.
- Malformed requests raise clear errors.

## See Also

- [PyNet: HTTP client](https://robcox2910.github.io/pynet/concepts/http-client/) -- the other side of the conversation: how to *send* a request instead of reading one.

## What's Next

The server has read the letter. Now it needs to write a reply!
Head to [Responses](responses.md).
