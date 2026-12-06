# Maintaining this wiki

This wiki is a mirror of `docs/wiki/` in the repo. The
workflow `.github/workflows/wiki.yml` publishes those
pages into the GitHub wiki on every push to main.

## The rules

- **Edit the repo, never the wiki.** The wiki is
  overwritten on every push. To change a page, edit
  the file under `docs/wiki/` and open a pull request.
- **Keep the Next chain closed.** Every page ends with
  a `Next:` link, and the chain visits every page
  exactly once before returning to Home. The test
  `test_wiki_next_chain_is_closed` in `tests/test_docs.py`
  checks this, run the tests before you push.
- **Links are relative.** Link to another wiki page by
  its file stem, like `[Lab 00, Setup](Lab-00-Setup)`.
  The test `test_wiki_links_resolve` checks every link.
- **Keep it plain.** GitHub wikis have no custom CSS.
  Use Markdown headings, lists, and code blocks.

## Adding a page

1. Create the file under `docs/wiki/`.
2. Add it to the Next chain: the previous page's
   `Next:` link points at it, and its `Next:` link
   points at the page that followed.
3. Add it to [Contents](Contents).
4. Run `python -m pytest tests/test_docs.py -q` and
   confirm the chain is still closed.

## The sidebar and footer

`_Sidebar.md` is the navigation shown on every page, and
`_Footer.md` is the line at the bottom of every page. Neither one
has a Next link, and neither is part of the Next chain. When you
add a page, add it to the sidebar too.

## First run

The wiki's git repository does not exist until the
first page is created in the Wiki tab on GitHub. If the
publish workflow fails to clone the wiki, create any
first page in the Wiki tab and re-run the workflow.

Next: [Home](Home)
