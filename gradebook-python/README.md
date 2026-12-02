# GradeBook API and tests (Python/Flask track, Labs 12 and 13)

Flask REST API for GradeBook with pytest API tests (Lab 12) and, in the Lab 13 branch, a small web page with Selenium UI tests.
This folder is self-contained: run every command from inside `gradebook-python/`.

```bash
cd gradebook-python
pip install -r requirements.txt
python -m src.api.app        # http://127.0.0.1:5000
pytest                       # all tests; coverage gate 85%
```

`src/gradebook/gradebook.py` is the `Student` class from the `sqe-gradebook` project. Two changes were needed for the API:
`Student.add_score` stored nothing because the `append` was unreachable (indented under the `raise`), and an `average()` method was added.

See `docs/api-exploration.md` for the manual exploration and observations.
