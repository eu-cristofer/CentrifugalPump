# Why

The web app gained five node forms, a zoom toolbar and Pump Selection (010_web-gaps).  The
documentation has training modules and developer tests, but nothing a user can follow to
accept or reject a version.

# Decisions (owner, 2026-12-16)

- Web app only.  Desktop, LaTeX/PDF and validation of the standards are out of scope.
- Written in Portuguese; button and field names stay in English, as the app shows them.
- Public test files only.

# Risks

- An expected result written from memory would fail a good version: read each one from the
  running app.
- The page goes stale when the app changes: it records the version it was checked against.
- It is the only Portuguese page on the site.
