"""film.py without the street and with 2K pictures: for views inside, needs a third of the memory"""
import os; os.environ.setdefault("TOWNS", "0"); os.environ.setdefault("TEX", "2048"); f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "film.py"); exec(compile(open(f, encoding="utf-8").read(), f, "exec"))
