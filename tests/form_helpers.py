"""Helpers for posting the same hidden form fields a browser sends."""
from html.parser import HTMLParser


class TokenParser(HTMLParser):
    token = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "input" and fields.get("name") == "csrf":
            self.token = fields["value"]


def csrf(response):
    parser = TokenParser()
    parser.feed(response.get_data(as_text=True))
    if not parser.token:
        raise AssertionError("Response has no CSRF field")
    return parser.token


def sign_in(client, username="leen", password="demo-student", **kwargs):
    return client.post(
        "/",
        data={"username": username, "password": password, "csrf": csrf(client.get("/"))},
        **kwargs,
    )
