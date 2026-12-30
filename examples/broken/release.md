# release: moved word for word from AGENTS.md

## Release steps

- Tag the build with the version in package.json.
- Run the smoke test on staging first.
- Post the change list before the deploy starts.
- Watch the error rate for 30 minutes after a deploy.
- Roll forward with a fix. Roll back only when users are blocked.
- Keep the last three builds ready to restore.
- Close the release ticket with a link to the build.

