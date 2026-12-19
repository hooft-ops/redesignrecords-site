#!/usr/bin/env python3
"""Rebuilds every generated file from data/catalogue.json: release pages, /label/, llms.txt,
llms-full.txt, catalogue.json and sitemap.xml. GitHub Actions runs this on every push to main
and once a day, so "out now" texts and the llms files follow the release dates by themselves."""
import os, sys
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import release_pages, knowledge, featured

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
today = date.today().isoformat()
release_pages.build(root, today)
knowledge.build(root, today)
featured.build(root)
