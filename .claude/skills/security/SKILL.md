---
name: security
description: "Use when adding an endpoint, permission, form, upload, setting, secret or header in the Django backend or the React app: access, validation, sessions, OWASP checklist."
---

# Security

SeenSaid holds research data that must stay blind: radiologists see images only. A leak is not only a privacy problem. It breaks the study. Treat access control as the main job.

## The model

| Who | How they get in | What they may reach |
|---|---|---|
| Admin | Invite-only account, role `admin` | Everything, including `reference` and `analysis` |
| Radiologist | Invite-only account, role `radiologist` | Their own worklist, the images of their assigned scans, their own reads. Nothing else |
| Anyone else | Nothing | Login page only. There is no sign-up page |

Blindness is enforced by import rules and a test (skill `django-modules`). This skill covers the rest.

## Rules for every change

1. **Every view declares a permission class.** Default is deny: `DEFAULT_PERMISSION_CLASSES` is authenticated only, and a test fails if a view has none of its own. Fail closed.
2. **Check the object, not only the role.** A radiologist asking for scan 7 must be assigned to scan 7. Without that check, changing an id in the URL reads someone else's scan (IDOR). Put the check in a selector, so every caller gets it.
3. **Validate input once, at the edge.** DRF serializers set `max_length`, ranges and allowed choices. Reject, do not repair. Services take typed dataclasses.
4. **Return less.** A serializer lists its fields by name. Never `fields = "__all__"` and never a whole model dict. Radiologist serializers have no report, label or indication field.
5. **ORM only.** No string-built SQL. If you must use raw SQL, bind parameters.
6. **Sessions and CSRF.** Session auth with `CsrfViewMiddleware` on. In production: `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SESSION_COOKIE_HTTPONLY`, `SameSite=Lax`, a session timeout. No token in `localStorage`. The React client sends the CSRF header on every write.
7. **Throttle** login and any endpoint a stranger can hit repeatedly (DRF throttles).
8. **Passwords.** Django validators on. Invite links expire and are single use.
9. **Uploads and images.** Cap size (`DATA_UPLOAD_MAX_MEMORY_SIZE`, `FILE_UPLOAD_MAX_MEMORY_SIZE`). Check the type from the bytes, not the name. Store under random names in `MEDIA_ROOT`, outside the repo. Serve scans only through an authenticated view that checks the assignment. Never add a static route for the media folder.
10. **Settings.** `DEBUG` is false outside dev. `DJANGO_SECRET_KEY` and hosts come from env. Run `python manage.py check --deploy` against the prod settings before a release.
11. **Headers.** `X_FRAME_OPTIONS = "DENY"`, nosniff, HSTS in prod, a strict referrer policy. Add a script policy before the app is hosted.
12. **Output.** React escapes text. No `dangerouslySetInnerHTML` and no `mark_safe` on data from a person.
13. **Secrets stay on the server.** Only `VITE_` variables reach the browser, and those must be safe to publish. Never log keys, cookies or session ids.
14. **Errors.** Show a plain sentence. Log the detail once on the server, without report text, reads or names.
15. **Logs carry ids and counts,** not answers, free text or filenames that hold a patient id.
16. **Dependencies.** Add as few as possible (skill `supply-chain`).
17. **Append-only reads.** A submitted read is never updated in place. A correction is a new read linked to the old one.

## OWASP Top 10:2025 as a pull request checklist

- [ ] **Broken access control:** each new endpoint has a permission class, an object check, and a test as admin, as each radiologist and as anonymous.
- [ ] **Security misconfiguration:** settings and headers unchanged or changed on purpose. No debug output in prod.
- [ ] **Supply chain:** new packages justified, lockfiles changed only for them.
- [ ] **Cryptographic failures:** no home-made crypto. Secrets from env.
- [ ] **Injection:** ORM only, no string-built SQL.
- [ ] **Insecure design:** the worst misuse of the feature was considered (can a reader infer the report? can they browse scans out of order?).
- [ ] **Authentication failures:** no new way around login. Invites expire.
- [ ] **Integrity failures:** uploads checked by bytes. Nothing from a file is executed.
- [ ] **Logging and alerting:** failures logged without study data.
- [ ] **Exceptional conditions:** bad file, empty worklist and database error fail closed with a plain message.

The longer review list is in `checklist.md`. Read it for a release or a new module.

## If you find a leak

Stop. Do not copy the secret or the data anywhere else. Tell the owner now. A leaked key is rotated by whoever issued it.
