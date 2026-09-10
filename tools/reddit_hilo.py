#!/usr/bin/env python3
"""
Baja un hilo completo de Reddit por la API oficial y lo deja en texto plano.

Sin dependencias: solo la biblioteca estandar.

Para que funcione hace falta una app de Reddit (una vez, dos minutos):

  1. https://www.reddit.com/prefs/apps  ->  "create another app..."
  2. Tipo: "script".  Nombre: el que quieras.
     redirect uri: http://localhost:8080   (no se usa, pero es obligatorio)
  3. Al crearla:
       - el client_id es la cadena corta bajo el nombre de la app
       - el client_secret aparece etiquetado como "secret"

Luego:

  set REDDIT_CLIENT_ID=...
  set REDDIT_CLIENT_SECRET=...
  python reddit_hilo.py 1wbb0mp

Tambien acepta la URL completa del post en vez del id.
"""

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

UA = "windows:dungeon-fp-lector:v1.0 (by /u/MAGNOSCRITO)"


def token(client_id, client_secret):
    """OAuth 'application only' — solo lectura de contenido publico."""
    datos = urllib.parse.urlencode({"grant_type": "client_credentials"}).encode()
    req = urllib.request.Request(
        "https://www.reddit.com/api/v1/access_token", data=datos
    )
    cred = f"{client_id}:{client_secret}".encode()
    import base64

    req.add_header("Authorization", b"Basic " + base64.b64encode(cred))
    req.add_header("User-Agent", UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["access_token"]


def bajar(tok, post_id):
    url = (
        f"https://oauth.reddit.com/comments/{post_id}"
        "?limit=500&depth=20&sort=top&raw_json=1"
    )
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"bearer {tok}")
    req.add_header("User-Agent", UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def recorrer(hijos, nivel=0):
    """Aplana el arbol de comentarios conservando la profundidad."""
    for h in hijos:
        clase, d = h.get("kind"), h.get("data", {})
        if clase == "more":
            ids = d.get("children") or []
            if ids:
                yield {"mas": len(ids), "ids": ids, "nivel": nivel}
            continue
        if clase != "t1":
            continue
        yield {
            "autor": d.get("author"),
            "puntos": d.get("score"),
            "cuando": d.get("created_utc"),
            "editado": bool(d.get("edited")),
            "texto": (d.get("body") or "").strip(),
            "id": d.get("id"),
            "nivel": nivel,
        }
        respuestas = d.get("replies")
        if isinstance(respuestas, dict):
            yield from recorrer(respuestas["data"]["children"], nivel + 1)


def main():
    if len(sys.argv) < 2:
        sys.exit("uso: python reddit_hilo.py <id-del-post | url>")

    arg = sys.argv[1]
    m = re.search(r"/comments/([a-z0-9]+)", arg)
    post_id = m.group(1) if m else arg

    cid = os.environ.get("REDDIT_CLIENT_ID")
    secret = os.environ.get("REDDIT_CLIENT_SECRET")
    if not cid or not secret:
        sys.exit(
            "Faltan REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET.\n"
            "Como sacarlas: lee la cabecera de este archivo."
        )

    try:
        tok = token(cid, secret)
    except urllib.error.HTTPError as e:
        sys.exit(f"No se pudo autenticar ({e.code}). Revisa id y secret.")

    datos = bajar(tok, post_id)
    post = datos[0]["data"]["children"][0]["data"]

    print("=" * 72)
    print(post.get("title", ""))
    print(
        f"u/{post.get('author')} | {post.get('score')} puntos | "
        f"{post.get('num_comments')} comentarios | "
        f"flair: {post.get('link_flair_text')}"
    )
    print("=" * 72)
    cuerpo = (post.get("selftext") or "").strip()
    if cuerpo:
        print(cuerpo)
    print("\n" + "-" * 72 + "\nCOMENTARIOS\n" + "-" * 72)

    total = 0
    pendientes = 0
    for c in recorrer(datos[1]["data"]["children"]):
        sangria = "    " * c["nivel"]
        if "mas" in c:
            pendientes += c["mas"]
            print(f"\n{sangria}[+{c['mas']} respuestas sin cargar]")
            continue
        total += 1
        marca = " (editado)" if c["editado"] else ""
        print(f"\n{sangria}--- u/{c['autor']} · {c['puntos']} puntos{marca} · {c['id']}")
        for linea in c["texto"].splitlines():
            print(f"{sangria}{linea}")

    print("\n" + "=" * 72)
    print(f"{total} comentarios recuperados", end="")
    print(f", {pendientes} sin cargar" if pendientes else "")

    destino = f"hilo_{post_id}.json"
    with open(destino, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    print(f"JSON completo en {destino}")


if __name__ == "__main__":
    main()
