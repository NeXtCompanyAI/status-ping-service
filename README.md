# status-ping-service

Minimal Python standard-library status ping utility with a JSON health check function and CLI.

## Development

The stack, the project layout and how to run it locally are described in
[docs/architecture.md](docs/architecture.md).

Run every test with:

```bash
bash scripts/test
```

## CI/CD

- Every pull request runs the `ci` check: the tests, and, when the product ships as a container,
  the image build and a check that the container starts (and becomes healthy, if it declares a
  health check). `main` accepts changes only through reviewed pull requests with a green `ci` check.
- Publishing a release delivers the product: a container image is pushed to `ghcr.io/nextcompanyai/status-ping-service` and verified,
  when the product ships as one.
