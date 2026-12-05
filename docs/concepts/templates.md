---
title: "Templates: form letters with blanks"
description: "How a template fills the blanks in an HTML page with real data, from a string or from a file."
---

# Templates

## Form Letters with Blanks

Imagine a birthday party invitation:

> Dear **{{ name }}**, you are invited to **{{ host }}**'s party
> on **{{ date }}** at **{{ time }}**!

You print 20 copies and fill in a different name on each one. The
invitation is the **template**, and the names are the **context**.

A web template works the same way -- it's HTML with `{{ blanks }}`
that get filled in with real data.

## How It Works

```python
from pyweb.template import render

html = render(
    "<h1>Hello, {{ name }}!</h1><p>Your score: {{ score }}</p>",
    {"name": "Alice", "score": 95},
)
print(html)
```

Output:

```
<h1>Hello, Alice!</h1><p>Your score: 95</p>
```

The engine finds every `{{ word }}` and replaces it with the matching
value from the context dictionary.

## Using Template Files

Instead of writing HTML in your Python code, you can put it in a file.
This example first makes a `templates` folder with a `greeting.html`
file inside it, then fills in the blanks from that file:

```python
from pathlib import Path

from pyweb.template import render_file

Path("templates").mkdir(exist_ok=True)
Path("templates/greeting.html").write_text(
    """<html>
<body>
    <h1>Hello, {{ name }}!</h1>
    <p>Welcome to {{ site_name }}.</p>
</body>
</html>
"""
)

html = render_file("templates/greeting.html", {
    "name": "Alice",
    "site_name": "PyWeb",
})
print(html)
```

Output:

```
<html>
<body>
    <h1>Hello, Alice!</h1>
    <p>Welcome to PyWeb.</p>
</body>
</html>
```

In a real project you would make `templates/greeting.html` in your
editor once, and keep it next to your code.

## What Happens to Missing Values?

If a placeholder has no matching key in the context, it stays as-is:

```python
from pyweb.template import render

print(render("Hello, {{ name }}!", {}))
```

Output:

```
Hello, {{ name }}!
```

This makes it easy to spot mistakes -- you'll see the raw `{{ name }}`
in your page instead of a blank space.

## A Word of Warning

`render` puts each value into the page exactly as it is. That is fine
for text you wrote yourself. If a value came from a visitor, it could
contain HTML tags that the browser would obey. `html_template` in
`pyweb.html` is a safer version that changes those characters first; see
[Escaping](escaping.md).

## What We Test

- Single and multiple placeholders are replaced.
- Missing keys are preserved (not errored).
- Integer and boolean values are converted to strings.
- Extra whitespace inside `{{ }}` is handled.
- Template files are loaded and rendered.

## What's Next

We have all the pieces -- parsing requests, building responses,
routing URLs, and rendering templates. Now we need to put them all
together. Head to [Server](server.md).
