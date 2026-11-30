# ohtuvarasto
tehtäville 3-13

## Web interface

The web interface uses Flask. Install the project dependencies and start the
development server from the repository root:

```sh
uv sync
uv run --directory src flask --app app run
```

Open the address printed by Flask (usually http://127.0.0.1:5000). Warehouses
and their stock are kept in memory and reset when the server restarts.

<!--START_SECTION:badges-->
[![CI](https://github.com/georgivaravko/ohtuvarasto/actions/workflows/main.yml/badge.svg)](https://github.com/georgivaravko/ohtuvarasto/actions/workflows/main.yml)
[![codecov](https://codecov.io/github/georgivaravko/ohtuvarasto/graph/badge.svg?token=P1UAFVV0GK)](https://codecov.io/github/georgivaravko/ohtuvarasto)
<!--END_SECTION:badges-->