# -*- coding: utf-8 -*-
"""
BAJAR FOTOS DE DRIVE A LA CARPETA img/
Uso (en la carpeta donde están los .html):
    python bajar_fotos.py
- Lee index.html, encuentra todos los ID de Drive y guarda cada foto como img/ID.jpg
- Si una foto ya existe, la salta. Puedes ejecutarlo varias veces.
- Las fotos deben estar compartidas como "Cualquier persona con el enlace".
- Después sube la carpeta img/ junto con index.html a tu repositorio. No hay que cambiar nada más:
  el sitio busca primero img/ y solo usa Drive si la foto no está.
- ANCHO: ancho máximo en píxeles (1600 es buen equilibrio entre calidad y peso).
"""
import re, os, sys, time, urllib.request
ANCHO = 1600          # <<< CAMBIA AQUÍ el ancho máximo de las fotos
import os
html = open('A_vivo.html' if os.path.exists('A_vivo.html') else 'index.html', encoding='utf-8').read()
# Busca todo lo que parezca un ID de Drive (28-44 caracteres entre comillas, con números y letras)
ids = set(re.findall(r'(?:"|\\"|\')([A-Za-z0-9_-]{28,44})(?:"|\\"|\')', html))
ids = {x for x in ids if re.search(r'\d', x) and re.search(r'[A-Za-z]', x) and x.startswith('1')}
# Se descartan los ID de VIDEOS y de CARPETAS (no son fotos)
no_fotos = set(re.findall(r'data-vid="([A-Za-z0-9_-]{25,})"', html))
no_fotos |= set(re.findall(r'folderview\?id=([A-Za-z0-9_-]{25,})', html)) | set(re.findall(r'folders/([A-Za-z0-9_-]{25,})', html))
ids -= no_fotos
os.makedirs('img', exist_ok=True)
print(f'{len(ids)} fotos por revisar')
ok = fallo = 0
for n, i in enumerate(sorted(ids), 1):
    destino = f'img/{i}.jpg'
    if os.path.exists(destino) and os.path.getsize(destino) > 2000:
        ok += 1; continue
    for url in (f'https://lh3.googleusercontent.com/d/{i}=w{ANCHO}',
                f'https://drive.google.com/thumbnail?id={i}&sz=w{ANCHO}',
                f'https://drive.google.com/uc?export=view&id={i}'):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30)
            datos = r.read()
            if r.headers.get('Content-Type', '').startswith('image') and len(datos) > 2000:
                open(destino, 'wb').write(datos); ok += 1
                print(f'[{n}/{len(ids)}] OK    {i}  {len(datos)//1024} KB'); break
        except Exception as e:
            err = str(e)
    else:
        fallo += 1; print(f'[{n}/{len(ids)}] FALLÓ {i}  ({err}) -> revisa que esté compartida como "Cualquier persona con el enlace"')
    time.sleep(0.4)      # pausa corta para no saturar a Google
print(f'\nListo: {ok} descargadas, {fallo} fallidas. Sube index.html + la carpeta img/')
