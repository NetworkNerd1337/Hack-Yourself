# Glossary

**Access control** — the check that the caller is
allowed to do what they are asking. Lab 01.

**Authentication** — proving who you are, usually by
logging in. Lab 04.

**Authorization** — proving you are allowed to do
something, after authentication. Lab 01.

**Brute force** — guessing passwords as fast as the
login answers. Stopped by lockouts. Lab 04.

**Cookie flags** — attributes on a cookie that protect
it: HttpOnly (JavaScript cannot read it), Secure (only
sent over HTTPS), SameSite (other sites cannot send
it). Lab 05.

**CSRF** — cross-site request forgery: another site
making your browser send a request you did not intend.
SameSite helps; a token is the full fix.

**Deserialization** — turning stored bytes back into an
object. Pickle is code; JSON is data. Lab 06.

**IDOR** — insecure direct object reference: an
endpoint that trusts an id in the URL without checking
it belongs to the caller. Lab 01.

**Injection** — user input changing the meaning of a
query, because the query and the input travel as one
string. Lab 02.

**Lockout** — refusing logins for an account after too
many failures. Lab 04.

**OWASP** — the Open Web Application Security Project.
Its Top 10 is the standard list of web
vulnerabilities; this series covers six of them.

**Parameterized query** — a query with placeholders,
where the values travel separately from the SQL. The
fix for injection. Lab 02.

**Payload** — the input that triggers a vulnerability:
a quote in a search box, a script in a review, a pickle
in a cookie.

**Session** — the server's memory of a login, keyed by
a token the browser carries in a cookie. Lab 04.

**SQL injection** — injection against a SQL database.
Lab 02.

**Stored XSS** — a script stored in the database and
served to every visitor who loads the page. Lab 03.

**XSS** — cross-site scripting: user input reaching a
page as code. Lab 03.

Next: [Contributing](Contributing)
