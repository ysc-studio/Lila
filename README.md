<p align="center"><img src="codigo/ui/logo.png" width="128" alt="Lila"></p>

<h1 align="center">Lila</h1>

<p align="center">Aplicación portable para Windows: descarga de video y audio, y conversor de imágenes.</p>

## Funciones

- Descarga de videos, shorts y playlists en MP4, MKV, WEBM o MOV.
- Extracción de audio en MP3, WAV, FLAC, M4A, OPUS, OGG o AAC.
- Historial con búsqueda y filtros.
- Conversión de imágenes por lotes a WebP, PNG o AVIF.
- Modo sin pérdida verificado píxel por píxel (WebP y PNG).
- Interfaz en español e inglés.

## Instalación

Descargá desde [Releases](https://github.com/ysc-studio/Lila/releases):

- `lila-setup.exe`: instalador con asistente en español o inglés.
- `lila.exe`: versión portable.

Lila avisa cuando hay una versión nueva y se actualiza desde la propia aplicación.

## Requisitos

- Windows 10 u 11 con Microsoft Edge.
- [ffmpeg](https://ffmpeg.org/) y [Deno](https://deno.com/) (o Node.js) para las descargas. Si faltan, Lila los instala con un botón usando winget.

## Ejecutar desde el código

```powershell
py -m pip install -r requirements.txt
py codigo/app.py
```

## Generar el portable

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1
```

Deja `lila.exe` en la raíz del proyecto. Si [Inno Setup 6](https://jrsoftware.org/isinfo.php) está instalado, también genera `lila-setup.exe`.

## Publicar una versión

1. Subir el número de `VERSION` en `codigo/app.py`.
2. Ejecutar `build.ps1`.
3. Crear un Release con el tag `vX.Y.Z` y adjuntar `lila.exe`, `lila-setup.exe` y `latest.json`.

## Tecnología

Python, Flask, yt-dlp, ffmpeg, Pillow, HTML, CSS y JavaScript.

## Uso

Descargá solo contenido propio o que tengas permiso para descargar, respetando los términos de cada sitio.

## Propiedad intelectual

© 2026 YSC - Francisco Espindola. Todos los derechos reservados. Ver [LICENSE](LICENSE).
