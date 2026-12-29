# Static site smoke tests

From the repository root, run with Python 3 and its standard library.

```sh
python3 tools/smoke_test.py
```

The suite rebuilds the site in a temporary copy and compares all ten outputs with the committed files, then builds both launch states there. It never writes to the working tree. Each check prints PASS or FAIL with the filename and reason. The final line totals the checks. Exit status 0 means all passed and 1 means at least one failed.

## Coverage

The same rules apply to `index.html`, `mba.html`, `mca.html`, `bba.html`, `bca.html`, `about.html`, `admissions.html`, `contact.html` and `404.html`.

- Exactly one h1, appearing first. Heading depth increases by at most one level at a time. Returning from h3 to h1 or h2 is allowed by the depth check.
- HTML language, viewport, title, description and canonical link.
- Exactly one JSON-LD script with valid JSON. Objects at any depth must omit `aggregateRating`, `review`, `award`, `ratingValue` and `reviewCount`.
- One each of main, nav and header, plus a `.skip-link` anchor pointing to an existing ID.
- Every image has an alt attribute, including empty alt for decorative images. At most two images may omit lazy loading. Each must have high fetch priority or the `knot` class.
- Internal href and src paths resolve to files. Relative paths, root paths and links to revaonline.in or its www host are local. Directories use index.html. Query strings and fragments do not affect file lookup.
- The `#lead` form contains a named, initially unchecked `#consent` checkbox and both response panels, `#failed` and `#ok`.
- The literal host `script.google.com` is absent from the six HTML sources.

The suite also parses `sitemap.xml`, requires at least one loc and checks every loc for an absolute HTTPS URL. It checks that `robots.txt` exists and contains more than whitespace.

## Limits

These are offline checks. They do not render pages, execute JavaScript, submit forms, contact external services or test anything requiring a browser or real device. They do not measure performance, verify deployment routing, audit accessibility, inspect external scripts for endpoints or validate fragment targets beyond the skip link. JSON syntax checks do not establish schema validity or claim accuracy.
