# Release process

1. Run `uv build --out-dir dist` and `uv run twine check dist/*`.
2. Merge changes with a conventional commit message into `main`.
3. Check the release workflow. Semantic-release determines the version,
   updates the changelog, and creates the tag and GitHub release.
4. Verify that the workflow tests the built wheel and publishes the
   distributions to TestPyPI and PyPI.

Do not create the release tag manually; semantic-release manages it.
