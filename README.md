# Zebitela

Este repositório guarda uma cópia do **Zebitela**, o blog do meu avô, que já faleceu. Fiz este arquivo para que suas postagens continuem acessíveis à família, aos amigos e a quem se lembra de passar por lá.

**[Visite o Zebitela](https://prof-ramos.github.io/zebitela-clone/)**

O blog foi publicado originalmente no [Blogger](https://zebitela.blogspot.com/) e tinha 12 postagens. Todas estão aqui, com o texto integral, as imagens e os vídeos — inclusive os vídeos que rodavam no YouTube, que foram baixados e agora são reproduzidos pelo próprio site. O visual é o tema original do blog, com os mesmos arquivos de imagem.

Esta versão é um arquivo estático, hospedado no GitHub Pages. Não é uma continuação do original: comentários e links externos não funcionam mais.

## O que está preservado

| Item | Situação |
| --- | --- |
| Postagens | 12 de 12 (texto completo) |
| Imagens do tema e dos posts | todas locais |
| Vídeos do YouTube | 6 de 8 baixados e hospedados em `videos/` |
| Seguidores do blog | 4, com as fotos de perfil |
| Comentários | nenhum existia no original |

Dois vídeos já não existem mais no YouTube e não foram encontrados no Internet Archive. Os posts que os usavam mostram um aviso e o link original.

O inventário completo, com tamanhos e hashes, está em [ARCHIVE.md](ARCHIVE.md).

## Estrutura

```
index.html                 página inicial (lista os posts)
20XX/XX/<slug>.html        as postagens, no mesmo caminho do Blogger
search/                    página de busca gerada pelo Blogger
assets/                    imagens, CSS, JS e ícones do tema
videos/                    vídeos do YouTube + pôsteres + metadados
.tools/                    scripts que normalizaram o arquivo
ARCHIVE.md                 manifesto do que foi preservado
```

## Rodando localmente

```sh
python3 -m http.server 8000
# abra http://localhost:8000/
```

Abrir os arquivos direto pelo `file://` também funciona, mas o servidor local reproduz melhor o comportamento do site.

## Notas sobre o arquivamento

- Os players do YouTube foram trocados por `<video>` apontando para as cópias em `videos/`, com link para o vídeo original.
- As imagens que vinham de outros sites (fundo do tema, foto da postagem sobre a Doação de Constantino) foram baixadas para `assets/`.
- Foram removidos apenas elementos que não funcionam fora do Blogger: barra de navegação, botões de compartilhamento, link de edição e o bloco de anúncios. O gadget de seguidores virou uma lista estática.
- Os vídeos em `videos/` são versões recomprimidas em H.264 (compatíveis com qualquer navegador). Os metadados originais do YouTube (`*.info.json`) e os pôsteres (`*.jpg`) ficam ao lado deles. Os arquivos de vídeo originais, sem recompressão, estão na [pasta pública de preservação no Google Drive](https://drive.google.com/drive/folders/17oDDJu5UvVlsRhRhrGuP4vN_U1glPVcc), junto aos metadados, pôsteres, hashes e um ZIP para download. Uma cópia local também é mantida fora do Git.

*Em memória do meu avô.*
