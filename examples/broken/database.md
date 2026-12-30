# database: moved word for word from AGENTS.md

## Database rules

- Every table has a primary key and a created_at column.
- Add an index before a list query ships.
- A migration never drops a column in the same release that stops using it.
- Test each migration on a copy with real row counts.
- Name foreign keys after the table they point to.
