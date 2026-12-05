---
title: "Routing: the mailroom"
description: "How a router sends each web address to the function that answers it, with path parameters, 404 and 405 answers, and which route wins."
---

# Routing

## The Mailroom

Imagine a big office building. Letters arrive at the front desk, and
the mail clerk sorts them: "This one goes to Room 201, this one to
Room 305, and this one... hmm, no room with that number -- return
to sender."

A **router** does the same thing for web requests. Each URL path
(like `/about` or `/api/scores`) is mapped to a **handler function**
that knows how to build the response.

## How It Works

```
Request: GET /about
    │
    └── Router checks its list:
            GET /        → index_handler     ✗ (wrong path)
            GET /about   → about_handler     ✓ Match!
            POST /api    → api_handler       ✗ (wrong method + path)
    │
    └── Calls about_handler(request) → Response
```

## Registering Routes

There are two ways to register a route:

### 1. Using Decorators (the Easy Way)

```python
from pyweb.request import parse_request
from pyweb.response import html_response, json_response
from pyweb.router import Router

router = Router()

@router.get("/")
def homepage(request):
    return html_response("<h1>Welcome!</h1>")

@router.get("/about")
def about(request):
    return html_response("<h1>About Us</h1>")

@router.post("/api/message")
def create_message(request):
    return json_response({"status": "received"})

reply = router.dispatch(parse_request("GET /about HTTP/1.1\r\n\r\n"))
print(reply.status, reply.body)
```

Output:

```
200 <h1>About Us</h1>
```

`router.dispatch(request)` is what the server calls for every request:
it finds the matching handler and returns that handler's response.

### 2. Using `add_route` (the Explicit Way)

```python
from pyweb.request import parse_request
from pyweb.response import html_response
from pyweb.router import Router

router = Router()

def contact_handler(request):
    return html_response("<h1>Contact Us</h1>")

router.add_route("GET", "/contact", contact_handler)

reply = router.dispatch(parse_request("GET /contact HTTP/1.1\r\n\r\n"))
print(reply.status, reply.body)
```

Output:

```
200 <h1>Contact Us</h1>
```

## What Happens When No Route Matches?

If someone visits `/nonexistent`, the router returns a **404 Not Found**
response. If they use the wrong method (POST on a GET-only route),
it returns **405 Method Not Allowed**.

## Path Parameters

You can put variables in the path using `<angle_brackets>`:

```python
from pyweb.request import parse_request
from pyweb.response import html_response
from pyweb.router import Router

router = Router()

@router.get("/users/<id>")
def get_user(request):
    user_id = request.params["id"]
    return html_response(f"<h1>User {user_id}</h1>")

reply = router.dispatch(parse_request("GET /users/42 HTTP/1.1\r\n\r\n"))
print(reply.status, reply.body)

for raw in ["GET /nonexistent HTTP/1.1\r\n\r\n", "POST /users/42 HTTP/1.1\r\n\r\n"]:
    reply = router.dispatch(parse_request(raw))
    print(reply.status, reply.headers.get("Allow"))
```

Output:

```
200 <h1>User 42</h1>
404 None
405 GET
```

Visiting `/users/42` sets `request.params["id"]` to `"42"`. The last two
lines show the misses: `/nonexistent` gets `404` with no `Allow` header
(so `None`), and a `POST` to a `GET`-only path gets `405` with an
`Allow` header listing the methods that would work.

## Which Route Wins?

The `Router` above checks its routes in order and takes the first that
fits. The `App` (see [The Async Server](async-server.md)) keeps its
routes in a `RouteTable`, which is a little smarter when two routes fit
the same path. It follows two rules:

1. **Literal pieces beat blanks.** Compare the two patterns piece by
   piece from the left. At the first place where one has plain text and
   the other has a blank like `<name>`, the plain text wins.
2. **Earlier routes win ties.** If neither is more specific, the one
   added first wins.

```python
from pyweb.routing import RouteTable

table = RouteTable()
table.add("GET", "/users/<name>", "any user")
table.add("GET", "/users/me", "just me")
table.add("GET", "/<section>/new", "new thing")

print(table.match("GET", "/users/me").value)   # just me: "me" beats <name>
print(table.match("GET", "/users/bob").value)  # any user
print(table.match("GET", "/users/new").value)  # any user: "users" beats <section>
```

Output:

```
just me
any user
any user
```

When nothing fits, the answer is `404`. When the path fits but only for
other methods, it's `405`, and the answer lists those methods (a `GET`
route answers `HEAD` too).

## What We Test

- Routes match by method AND path.
- Unmatched paths return 404.
- Wrong method returns 405.
- Multiple routes work together.
- Decorators register routes correctly.

## What's Next

We can serve different pages for different URLs. But what if we
want to put real data into our HTML? Head to [Templates](templates.md).
