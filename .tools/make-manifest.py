#!/usr/bin/env python3
"""Gera o manifesto ARCHIVE.md a partir do feed do blog e dos arquivos locais."""
import hashlib
import json
import os
import re
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NS = {"a": "http://www.w3.org/2005/Atom"}

VIDEOS = {
    "MLPp4gXUY3o": ("God Will Take Care of You — Venz Dee Tv", "arquivado"),
    "u0CRAavN4EI": ("Go Down Moses — Sullivan's Travels (1941) — Jorge Curioso", "arquivado"),
    "YUtoL-IDUlk": ("Gioacchino Rossini — La calunnia è un venticello — leox747", "arquivado"),
    "DVnhSVI04OQ": ("Wander Carlos e a sogra — jabarede", "arquivado"),
    "lP_zxZSIo2U": ("Debate: A Unicamp Contra o Golpe — ADunicamp", "arquivado"),
    "qCzS4Mo9Pn4": ("Cid Moreira — Não sejais ansiosos — ZécaRabello Filho", "arquivado"),
    "tEjdnTMuIw0": ("Amanhã pode ser muito tarde (incorporado no post)", "indisponível"),
    "LS8PpRMGLbc": ("Vídeo citado no post 'Jesus, o Propiciador'", "indisponível"),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def human(size):
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{size} B"
        size /= 1024


def main():
    feed = os.path.join(ROOT, "assets/zebitela.blogspot.com/zebitela.blogspot.com_feeds_posts_default.bin")
    tree = ET.parse(feed)
    entries = []
    for e in tree.getroot().findall("a:entry", NS):
        title = e.find("a:title", NS).text
        published = e.find("a:published", NS).text
        link = e.find("a:link[@rel='alternate']", NS).get("href")
        content = e.find("a:content", NS).text or ""
        ids = sorted(set(re.findall(r'youtube\.com/(?:embed/|v/|watch\?v=)([A-Za-z0-9_-]{6,})', content)))
        entries.append((published[:10], title, link, ids))

    rows = []
    for published, title, link, ids in sorted(entries):
        local = link.replace("http://zebitela.blogspot.com/", "")
        media = ", ".join(
            f"`{i}` ({VIDEOS.get(i, ('?', '?'))[1]})" for i in ids
        ) or "—"
        rows.append(f"| {published} | {title} | [{local}]({local}) | {media} |")

    video_lines = []
    for vid, (desc, status) in VIDEOS.items():
        path = os.path.join(ROOT, "videos", f"{vid}.mp4")
        if os.path.exists(path):
            size = human(os.path.getsize(path))
            digest = sha256(path)[:16]
            video_lines.append(f"| `{vid}` | {desc} | {status} | {size} | `{digest}…` |")
        else:
            video_lines.append(f"| `{vid}` | {desc} | {status} | — | — |")

    assets = []
    for base in ("assets", "videos"):
        for dirpath, _d, files in os.walk(os.path.join(ROOT, base)):
            for f in sorted(files):
                if f.endswith((".mp4", ".jpg", ".jpeg", ".png", ".gif", ".ico")):
                    p = os.path.join(dirpath, f)
                    rel = os.path.relpath(p, ROOT)
                    assets.append((rel, os.path.getsize(p), sha256(p)[:16]))
    assets.sort()

    total = sum(size for _r, size, _h in assets)

    out = []
    out.append("# Manifesto do arquivo\n")
    out.append("Inventário do que este repositório preserva do Zebitela "
               "(http://zebitela.blogspot.com/). Gerado por `.tools/make-manifest.py`.\n")
    out.append("## Postagens\n")
    out.append("| Data | Título | Arquivo local | Mídia |")
    out.append("| --- | --- | --- | --- |")
    out.extend(rows)
    out.append("")
    out.append(f"Total: **{len(entries)} postagens**, "
               "que é o número completo de publicações do blog original.\n")
    out.append("## Vídeos do YouTube\n")
    out.append("| ID | Descrição | Situação | Tamanho local | SHA-256 |")
    out.append("| --- | --- | --- | --- | --- |")
    out.extend(video_lines)
    out.append("")
    out.append("Os vídeos arquivados são reproduzidos pelo próprio site, em "
               "`videos/`. Os dois vídeos indisponíveis saíram do YouTube antes "
               "do arquivamento e não foram encontrados no Internet Archive; "
               "o post que os usava aponta para o endereço original.\n")
    out.append("As cópias originais sem recompressão, os metadados, os pôsteres e "
               "o ZIP de preservação estão na [pasta pública do Google Drive](https://drive.google.com/drive/folders/17oDDJu5UvVlsRhRhrGuP4vN_U1glPVcc). "
               "Os hashes completos dos originais estão em `originais/SHA256SUMS` na pasta.\n")
    out.append("## Imagens e mídia\n")
    out.append(f"**{len(assets)} arquivos**, {human(total)} no total.\n")
    out.append("| Arquivo | Tamanho | SHA-256 |")
    out.append("| --- | --- | --- |")
    for rel, size, digest in assets:
        out.append(f"| `{rel}` | {human(size)} | `{digest}…` |")
    out.append("")

    with open(os.path.join(ROOT, "ARCHIVE.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    print(f"ARCHIVE.md gerado: {len(entries)} posts, {len(assets)} mídias, {human(total)}")


if __name__ == "__main__":
    main()
