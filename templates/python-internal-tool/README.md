# Python internal tool starter

A Python 3.14 command-line starting point with no external dependencies or
infrastructure assumptions. Adapt the interface, permissions and tests to the
tool's responsibilities before use.

```sh
python3 src/main.py --help
python3 -m unittest discover -s tests -v
python3 -m compileall -q src tests
```
