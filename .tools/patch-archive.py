#!/usr/bin/env python3
"""Normaliza o arquivo estático do Zebitela.

- Troca os players do YouTube por vídeos locais (quando arquivados).
- Aponta miniaturas do YouTube para cópias locais.
- Localiza imagens externas.
- Corrige caminhos relativos quebrados (assets/... em páginas aninhadas).
- Remove botões de compartilhamento/edição do Blogger e o script do AdSense,
  que ficam quebrados em um arquivo estático.

Idempotente: pode ser executado várias vezes.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

VIDEOS = {
    "MLPp4gXUY3o": (425, 344),
    "u0CRAavN4EI": (425, 344),
    "YUtoL-IDUlk": (425, 344),
    "DVnhSVI04OQ": None,
    "lP_zxZSIo2U": (459, 344),
    "qCzS4Mo9Pn4": (459, 344),
}

DRIVE_ORIGINALS = {
    "MLPp4gXUY3o": "1Iv4TvKrtbE8nM2NCKjl686feRWsCySeM",
    "u0CRAavN4EI": "16R3VSjTpUHvTDIitPxdTjIR7CTXYsNbd",
    "YUtoL-IDUlk": "1emEeJ6QtnI_dRWKTQis2gilX2pxE_nxX",
    "DVnhSVI04OQ": "1XzIA2Q1Mg28X-iQtyRag7BDsUWL_-oxm",
    "lP_zxZSIo2U": "18ypE3pO7Bpch1Pih10yFBhWPXg0qzXkN",
    "qCzS4Mo9Pn4": "1mJeQ4FQhx2qIObok5HKtliwTqgUA3IWV",
}


DEAD_VIDEOS = {
    "tEjdnTMuIw0": (480, 270),
}


def rel_prefix(page_path):
    depth = os.path.relpath(page_path, ROOT).count(os.sep)
    return "../" * depth


def video_block(vid, rel, w, h):
    return (
        '<div class="archive-video">'
        '<video controls preload="none" '
        f'poster="{rel}videos/{vid}.jpg" width="{w}" height="{h}" '
        'style="max-width:100%;height:auto;background:#000;">'
        f'<source src="{rel}videos/{vid}.mp4" type="video/mp4">'
        "Seu navegador não suporta vídeo HTML5."
        "</video>"
        '<p style="font-size:11px;color:#666;margin:4px 0 0;">'
        "Vídeo arquivado neste site. "
        f'<a href="https://www.youtube.com/watch?v={vid}" rel="noopener">'
        "Ver o original no YouTube</a> · "
        f'<a href="https://drive.google.com/file/d/{DRIVE_ORIGINALS[vid]}/view?usp=drivesdk" rel="noopener">'
        "Cópia original no Google Drive</a></p>"
        "</div>"
    )


def dead_video_block(vid, w, h):
    return (
        '<div class="archive-video">'
        f'<div style="width:{w}px;max-width:100%;height:{h}px;background:#111;'
        "color:#ddd;display:flex;align-items:center;justify-content:center;"
        'font-family:sans-serif;font-size:13px;text-align:center;padding:8px;box-sizing:border-box;">'
        "Vídeo indisponível<br>não foi possível recuperar uma cópia"
        "</div>"
        '<p style="font-size:11px;color:#666;margin:4px 0 0;">'
        f"Este vídeo (ID <code>{vid}</code>) não existe mais no YouTube. "
        f'<a href="https://www.youtube.com/watch?v={vid}" rel="noopener">'
        "Tentar no YouTube</a></p>"
        "</div>"
    )


def patch(text, rel, report, name):
    # 1. Players <object><embed> do YouTube antigo.
    for vid, dims in VIDEOS.items():
        w, h = dims or (425, 344)
        pattern = re.compile(
            r'<object[^>]*>(?:(?!</object>).)*?</object>', re.S
        )
        for m in list(pattern.finditer(text)):
            if vid in m.group(0) and "youtube" in m.group(0):
                text = text[: m.start()] + video_block(vid, rel, w, h) + text[m.end():]
                report.append(f"{name}: <object> -> video {vid}")
                break

    # 2. iframes do YouTube.
    pattern = re.compile(r'<iframe[^>]*?src=["\']([^"\']*youtube[^"\']*)["\'][^>]*?>', re.S)
    for m in list(pattern.finditer(text)):
        tag = m.group(0)
        vid = None
        mm = re.search(r'/embed/([A-Za-z0-9_-]{6,})', m.group(1))
        if mm:
            vid = mm.group(1)
        wm = re.search(r'width=["\']?(\d+)', tag)
        hm = re.search(r'height=["\']?(\d+)', tag)
        w = int(wm.group(1)) if wm else 425
        h = int(hm.group(1)) if hm else 344
        if vid in VIDEOS:
            text = text.replace(tag, video_block(vid, rel, w, h), 1)
            report.append(f"{name}: iframe -> video {vid}")
        elif vid in DEAD_VIDEOS:
            text = text.replace(tag, dead_video_block(vid, w, h), 1)
            report.append(f"{name}: iframe -> aviso de vídeo indisponível {vid}")

    # 3. Miniaturas do YouTube.
    def thumb(m):
        vid = m.group(1)
        local = f"{rel}videos/{vid}.jpg"
        if os.path.exists(os.path.join(ROOT, f"videos/{vid}.jpg")):
            return local
        if os.path.exists(os.path.join(ROOT, f"assets/youtube/{vid}.jpg")):
            return f"{rel}assets/youtube/{vid}.jpg"
        return m.group(0)

    text = re.sub(
        r'https?://i\d?\.ytimg\.com/vi/([A-Za-z0-9_-]+)/(?:hq|mq|sd|maxres)?default\.jpg',
        thumb,
        text,
    )

    # 4. Imagens externas localizadas.
    text = text.replace(
        "http://www.historiadomundo.com.br/upload/Doacao%20de%20Constantino%20-%20H%20DOMUNDO.jpg",
        f"{rel}assets/historiadomundo.com.br/doacao-de-constantino.jpg",
    )
    text = text.replace(
        "http://photos1.blogger.com/pbp.gif",
        f"{rel}assets/photos1.blogger.com/pbp.gif",
    )

    # 5. Caminhos de assets sem o prefixo correto em páginas aninhadas.
    if rel:
        text = re.sub(
            r'(src|href)="assets/', lambda m: f'{m.group(1)}="{rel}assets/', text
        )

    # 6. Remove botões de compartilhamento e o link de edição do Blogger.
    text, n = re.subn(
        r"<div class='post-share-buttons goog-inline-block'>.*?</div>\s*</div>",
        "</div>",
        text,
        flags=re.S,
    )
    if n:
        report.append(f"{name}: {n} bloco(s) de compartilhamento removido(s)")
    text, n = re.subn(
        r"<span class='item-control blog-admin pid-\d+'>.*?</span>\s*</span>",
        "</span>",
        text,
        flags=re.S,
    )
    if n:
        report.append(f"{name}: {n} link(s) de edição removido(s)")

    # 7. Script do AdSense quebrado.
    text, n = re.subn(
        r"<script type=\"text/javascript\">\s*\(function\(\) \{\s*var script = document\.createElement\('script'\);.*?\}\)\(\);\s*</script>",
        "",
        text,
        flags=re.S,
    )
    if n:
        report.append(f"{name}: script do AdSense removido")

    return text


def main():
    report = []
    pages = []
    for dirpath, _dirnames, filenames in os.walk(ROOT):
        if ".git" in dirpath or ".tools" in dirpath:
            continue
        for f in filenames:
            if f.endswith(".html"):
                pages.append(os.path.join(dirpath, f))
    for page in sorted(pages):
        rel = rel_prefix(page)
        with open(page, encoding="utf-8") as fh:
            original = fh.read()
        patched = patch(original, rel, report, os.path.relpath(page, ROOT))
        if patched != original:
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(patched)
    for line in report:
        print(line)
    print(f"\n{len(pages)} páginas verificadas, {len({l.split(':')[0] for l in report})} alteradas.")


if __name__ == "__main__":
    sys.exit(main())
