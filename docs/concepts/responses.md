---
title: "Responses: writing the reply"
description: "How a web server writes an HTTP response: status codes, headers and a body, and PyWeb's helpers for HTML, JSON and text."
---

# Responses

## The Reply Letter

When the server gets a request, it needs to send back a **response**.
Think of it as the reply letter -- it tells the browser what happened
and includes the content it asked for.

## The Three Parts

### 1. The Status Line

```
HTTP/1.1 200 OK
```

The **status code** is a number that says what happened:

| Code | Meaning | Analogy |
|------|---------|---------|
| **200** | OK -- here's your page | "Found it! Here you go." |
| **201** | Created -- made something new | "Done! I created it for you." |
| **301** | Moved -- it's at a new address | "They moved. Try this address." |
| **400** | Bad Request -- I don't understand | "Your letter doesn't make sense." |
| **404** | Not Found -- page doesn't exist | "No one lives at that address." |
| **405** | Method Not Allowed -- wrong verb | "You can visit but not deliver." |
| **500** | Server Error -- something broke | "Sorry, I dropped your letter." |

### 2. The Headers

```
Content-Type: text/html
Content-Length: 42
```

Headers tell the browser what kind of content is coming and how big it
is. The content might be HTML (the language web pages are written in),
JSON (a text format for data) or an image.

### 3. The Body

The actual content -- the HTML page, the JSON data, or the image.

Computers send everything down the wire as **bytes** (small numbers
from 0 to 255). Text (like HTML) is turned into bytes using UTF-8, the
usual rule for turning letters into numbers, before it's sent. But a
picture isn't text at all -- it's just a long list of numbers -- so PyWeb
lets a body be raw **bytes** too, and sends them exactly as they are.
Trying to read a PNG as text would be like trying to read a photo out loud.

## Building Responses in PyWeb

```python
from pyweb.response import html_response, json_response, not_found, text_response

page = html_response("<h1>Hello!</h1>")
print(page.status, page.headers["Content-Type"])

api = json_response({"name": "Pikachu", "power": 55})
print(api.status, api.headers["Content-Type"], api.body)

text = text_response("Just some text")
print(text.status, text.headers["Content-Type"])

missing = not_found("No such page")
print(missing.status, missing.body)

print(page.to_bytes().decode())
```

Output:

```
200 text/html; charset=utf-8
200 application/json {"name": "Pikachu", "power": 55}
200 text/plain
404 <h1>404</h1><p>No such page</p>
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 15

<h1>Hello!</h1>
```

Each helper sets the right `Content-Type` for you. `to_bytes()` turns
the reply into the exact text that goes down the wire, and it works out
`Content-Length` (the size of the body in bytes) by itself.

## What We Test

- Responses serialise to valid HTTP bytes.
- Content-Length is calculated automatically.
- Helper functions set the right Content-Type.
- Status codes map to the right phrases.

## What's Next

We can read letters and write replies. But how does the server know
*which* reply to send? Head to [Routing](routing.md).
