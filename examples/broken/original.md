# Team rules

## Always

- Never push to main without a green build.
- Ask before you delete data.

## Release steps

- Tag the build with the version in package.json.
- Run the smoke test on staging first.
- Post the change list before the deploy starts.
- Watch the error rate for 30 minutes after a deploy.
- Roll forward with a fix. Roll back only when users are blocked.
- Never deploy after 4 pm on a Friday.
- Keep the last three builds ready to restore.
- Close the release ticket with a link to the build.

## Design tokens

- Use the spacing scale: 4, 8, 12, 16, 24 and 32.
- Body text is 16 px with a line height of 1.5.
- One accent colour per screen.
- Every input has a visible label.
- Icons are 20 px and share one stroke width.
- Check each screen at 390 px wide.

## Database rules

- Every table has a primary key and a created_at column.
- Add an index before a list query ships.
- A migration never drops a column in the same release that stops using it.
- Test each migration on a copy with real row counts.
- Name foreign keys after the table they point to.
