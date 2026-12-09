# URL shortener

## Behavior

A person submits a long URL and receives a new short link.

The short link has the form `localhost:<port>/<slug>`. `<port>` is the port the API is listening on. Opening the short link is handled by that API: it records the click, then sends the browser to the original long URL. The web UI is not on that path.

Every submission creates a new short link, even when that same long URL is already stored.

The slug is short and alphanumeric. It is the shortest base62 encoding of a new monotonic id for that link, with no padding. The alphabet is `0-9`, then `a-z`, then `A-Z`. Two creates never share a slug.

The link record stores the short code, the long URL, a click count, the time it was created, and the time it was last clicked. The short code is indexed for lookup. Click count starts at zero. Last clicked is unset until the first click.

Each open of a known short link counts as one click: click count increases by one, last clicked becomes that click’s time, and a history event is stored for that link with the clicker’s IP address and user agent.

The web UI is where a person creates a link and reads what was stored:

- A form accepts a long URL and shows the new short link.
- A list shows each link with its click count and last clicked time.
- Each link can show its click history: IP address and user agent for every click.

## Acceptance criteria

1. Submitting a long URL returns a short link of the form `localhost:<port>/<slug>`, where `<port>` is the API port and `<slug>` matches `^[0-9a-zA-Z]+$`.
2. The slug is the shortest base62 encoding of a new monotonic id. A later create receives a greater id than an earlier create. The encoding uses alphabet `0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ` and does not pad.
3. Submitting the same long URL again returns a different slug and a different short link.
4. Opening a known short link sends the browser to the long URL that was submitted for that link.
5. That open increases the link’s click count by one and sets last clicked to the time of the click.
6. That open appends one history event for that link containing the clicker’s IP address and user agent.
7. Before any open, click count is zero and last clicked is unset. History for that link is empty.
8. Opening an unknown slug does not redirect and does not record a click.
9. A submission that does not include a usable long URL is rejected and creates no link.
10. Lookup of a link by its short code uses an index on that short code.
11. The web UI can submit a long URL and display the returned short link.
12. The web UI can list links with click count and last clicked time.
13. The web UI can show, for one link, each click’s IP address and user agent.
14. Creating a link and reading click count, last clicked, and history go through the web UI. The redirect and the click write happen on the API.

## Out of scope

- Choosing a custom slug.
- Returning an existing short link when the long URL was submitted before.
- Editing or deleting a link.
- Expiring a link.
- Accounts, API keys, or other authentication.
- Anything on the click record besides IP address and user agent.
- Putting the web UI on the redirect path.
- Random or fixed-length slugs instead of the shortest base62 id.
