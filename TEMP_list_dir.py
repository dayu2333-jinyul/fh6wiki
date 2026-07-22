#!/usr/bin/env python3
import os
import sys

root = "/Users/jin/Desktop/sites/内容站/fh6wiki"

# List top-level HTML files
print("=== Top-level HTML files ===")
for f in sorted(os.listdir(root)):
    if f.endswith('.html'):
        print(f)

print("\n=== Blog articles ===")
blog_dir = os.path.join(root, "blog")
if os.path.isdir(blog_dir):
    for f in sorted(os.listdir(blog_dir)):
        if f.endswith('.html'):
            print(f"blog/{f}")

print("\n=== Vehicle pages ===")
vehicles_dir = os.path.join(root, "vehicles")
if os.path.isdir(vehicles_dir):
    for f in sorted(os.listdir(vehicles_dir)):
        if f.endswith('.html'):
            print(f"vehicles/{f}")

print(f"\n=== Total file count ===")
total = sum(1 for dirpath, dirnames, filenames in os.walk(root) for f in filenames if f.endswith('.html'))
print(f"Total .html files: {total}")
