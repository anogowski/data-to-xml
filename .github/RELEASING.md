# Release process

1. Run `uv build --out-dir dist` and `uv run twine check dist/*`.
2. Create a commit on the `main` branch.
3. Create a version tag in the form `vX.Y.Z`, for example `v1.0.9`.
4. Push the commit and tag with `git push --atomic origin main v1.0.9`.
