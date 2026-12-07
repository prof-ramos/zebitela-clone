#!/usr/bin/env python3
"""Remove widgets do Blogger que não funcionam em um arquivo estático.

O navbar e o gadget de seguidores dependem de iframes servidos por
blogger.com; offline eles aparecem como caixas vazias com ícone quebrado.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def remove_div_block(text, start_index):
    """Remove o elemento <div> que começa em start_index, respeitando aninhamento."""
    depth = 0
    i = start_index
    tag = re.compile(r"<div\b|</div>")
    while True:
        m = tag.search(text, i)
        if not m:
            return text
        if m.group(0) == "</div>":
            depth -= 1
            if depth == 0:
                return text[:start_index] + text[m.end():]
        else:
            depth += 1
        i = m.end()


def drop_widget(text, marker):
    while True:
        i = text.find(marker)
        if i == -1:
            return text
        new = remove_div_block(text, i)
        if new == text:
            return text
        text = new


def main():
    changed = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        if ".git" in dirpath or ".tools" in dirpath:
            continue
        for f in filenames:
            if not f.endswith(".html"):
                continue
            path = os.path.join(dirpath, f)
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            original = text
            text = drop_widget(text, "<div class='widget Followers'")
            text = drop_widget(text, "<div class='navbar section'")
            if text != original:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)
                changed += 1
                print(f"limpo: {os.path.relpath(path, ROOT)}")
    print(f"{changed} páginas alteradas")


if __name__ == "__main__":
    sys.exit(main())
