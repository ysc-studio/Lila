let LANG = 'es';

const EN = {
  'Bajar': 'Download', 'Imágenes': 'Images',
  'Carpeta de descargas (clic para cambiar)': 'Download folder (click to change)',
  'Abrir carpeta': 'Open folder', 'Cerrar Lila': 'Quit Lila', 'Idioma': 'Language',
  'Link de YouTube — video, short o playlist': 'YouTube link — video, short or playlist',
  'Pegar': 'Paste', 'Ver': 'Check', 'Video': 'Video', 'Solo audio': 'Audio only',
  'Resolución': 'Resolution', 'Formato': 'Format', 'Códec': 'Codec', 'Extras': 'Extras', 'Calidad': 'Quality',
  'Portada y metadatos': 'Cover art and metadata', 'Subtítulos (es / en)': 'Subtitles (es / en)',
  'cambiar': 'change', 'En curso': 'In progress', 'Historial': 'History', 'Vaciar historial': 'Clear history',
  'Buscar por título o canal': 'Search by title or channel', 'Todo': 'All', 'Audio': 'Audio', 'Fallidos': 'Failed',

  'Enter para ver · Ctrl+Enter para bajar directo': 'Enter to check · Ctrl+Enter to download right away',
  'MP3 a 320 kbps constante: lo más alto que permite el formato.': 'Constant 320 kbps MP3: the highest the format allows.',
  'Sin compresión: guarda el audio tal cual llega, sin perder nada más. Pesa ~10 MB por minuto.': 'Uncompressed: keeps the audio exactly as received, with no further loss. About 10 MB per minute.',
  'Igual que WAV pero comprimido sin pérdida, con portada y etiquetas.': 'Like WAV but losslessly compressed, with cover art and tags.',
  'AAC en contenedor M4A. Ideal para celular / iTunes.': 'AAC in an M4A container. Great for phones / iTunes.',
  'Es el audio original de YouTube, sin recodificar. La mejor relación calidad/tamaño.': "YouTube's original audio, not re-encoded. Best quality for its size.",
  'Vorbis en contenedor OGG.': 'Vorbis in an OGG container.', 'AAC crudo (.aac).': 'Raw AAC (.aac).',
  'máx': 'max', 'Máx': 'Max', 'sin pérdida': 'lossless', 'original': 'original',
  'Elige lo de mayor calidad que haya (suele ser AV1 o VP9).': 'Picks the highest quality available (usually AV1 or VP9).',
  'El más compatible (TV, editores, WhatsApp). YouTube lo da hasta 1080p.': 'The most compatible (TV, editors, WhatsApp). YouTube offers it up to 1080p.',
  'Buena calidad, hasta 4K/8K y HDR.': 'Good quality, up to 4K/8K and HDR.',
  'El más nuevo y eficiente. Algunos reproductores viejos no lo abren.': "The newest and most efficient. Some old players can't open it.",
  ' Fuente en YouTube: ~{n} kbps.': ' YouTube source: ~{n} kbps.',
  'Se guarda en {p}': 'Saving to {p}',
  '¿Cerrar Lila? Las descargas en curso se cortan.': 'Quit Lila? Downloads in progress will stop.',
  'Lila está cerrada. Ya podés cerrar esta ventana.': 'Lila is closed. You can close this window.',
  'Leyendo el video…': 'Reading the video…', 'Sin título': 'Untitled',
  'playlist · <b>{n}</b> videos': 'playlist · <b>{n}</b> videos', 'hasta': 'up to', 'audio': 'audio', '{n} vistas': '{n} views',
  'Pegalo con Ctrl+V': 'Paste it with Ctrl+V', 'En camino': 'On its way',
  'nada bajando': 'nothing downloading', 'Pegá un link arriba para empezar.': 'Paste a link above to start.',
  'bajando': 'downloading', 'bajando audio': 'downloading audio', 'uniendo / convirtiendo': 'merging / converting',
  'en cola': 'queued', 'listo': 'done', 'error': 'error', 'cancelado': 'canceled', 'quedan {t}': '{t} left',
  'Cancelar': 'Cancel', 'Reproducir': 'Play', 'Mostrar en carpeta': 'Show in folder',
  'recién': 'just now',
  '<b>{ok}</b> bajados · <b>{v}</b> videos · <b>{a}</b> audios · <b>{s}</b> en total': '<b>{ok}</b> downloaded · <b>{v}</b> videos · <b>{a}</b> audios · <b>{s}</b> total',
  'todavía vacío': 'nothing here yet', 'sin resultados': 'no results', 'Probá con otra búsqueda.': 'Try another search.',
  'Lo que bajes queda anotado acá.': 'Everything you download is listed here.',
  'archivo movido o borrado': 'file moved or deleted',
  'Bajar de nuevo igual': 'Download again', 'Usar este link': 'Use this link', 'Quitar del historial': 'Remove from history',
  'Mostrar más ({n})': 'Show more ({n})',
  '¿Vaciar todo el historial? Los archivos no se borran.': 'Clear the whole history? Your files are not deleted.',
  'No puedo hablar con Lila': "Can't reach Lila", 'Algo falló': 'Something went wrong',
  'soltá tus imágenes acá': 'drop your images here',
  'o hacé clic para elegirlas · PNG, JPG, GIF, BMP, TIFF, WebP… todas las que quieras': 'or click to choose them · PNG, JPG, GIF, BMP, TIFF, WebP… as many as you like',
  'Convertir a': 'Convert to', 'Mantener EXIF y perfil de color': 'Keep EXIF and color profile',
  'Si queda más pesada, no la guardo': "Don't save it if it ends up bigger",
  'Convertir': 'Convert', 'Limpiar lista': 'Clear list',
  'También podés arrastrar imágenes a cualquier parte de la ventana': 'You can also drag images anywhere in the window',
  'WebP: el formato liviano para web. En modo sin pérdida queda idéntica píxel por píxel y mantiene transparencia y animaciones.': 'WebP: the lightweight web format. In lossless mode it is identical pixel by pixel and keeps transparency and animation.',
  'AVIF: el más liviano de todos, ideal para fotos. Solo existe en calidad alta (no tiene modo sin pérdida).': 'AVIF: the lightest of all, great for photos. High quality only (no lossless mode).',
  'PNG optimizado: recomprime al máximo sin tocar un píxel. Útil para achicar PNG pesados sin cambiar de formato.': 'Optimized PNG: maximum recompression without touching a pixel. Shrinks heavy PNGs without changing format.',
  'Idéntica al original, píxel por píxel. Después de convertir, Lila abre la nueva y la compara contra la original: si no son iguales, no la guarda.': "Identical to the original, pixel by pixel. After converting, Lila compares the new file with the original: if they differ, it isn't saved.",
  'Calidad 95%: a simple vista no se nota diferencia, pero no es idéntica. Sirve para fotos JPG, que en modo sin pérdida suelen quedar más pesadas.': "95% quality: no visible difference, but not identical. Useful for JPG photos, which usually get bigger in lossless mode.",
  'AVIF no tiene modo sin pérdida': 'AVIF has no lossless mode',
  'Sin pérdida': 'Lossless', 'idéntica': 'identical', 'Alta': 'High', 'casi idéntica': 'nearly identical',
  'Se guardan en {p}': 'Saving to {p}',
  'La carpeta todavía no existe: se crea al convertir la primera': "The folder doesn't exist yet: it's created with your first conversion",
  '{n} archivo(s) no son imágenes y los salteé': 'Skipped {n} file(s) that are not images',
  'Convirtiendo…': 'Converting…', 'Convertir {n} imagen': 'Convert {n} image', 'Convertir {n} imágenes': 'Convert {n} images',
  '<b>{n}</b> en la lista · <b>{d}</b> convertidas': '<b>{n}</b> in the list · <b>{d}</b> converted',
  'ahorraste': 'saved',
  'sin imágenes todavía': 'no images yet', 'Las que sueltes arriba aparecen acá.': 'Whatever you drop above shows up here.',
  'en espera': 'waiting', 'convirtiendo…': 'converting…', '✓ idéntica verificada': '✓ verified identical', 'animada': 'animated',
  '{f} calidad alta': '{f} high quality',
  'no la guardé: en {f} pesaba {s} (más que el original)': 'not saved: as {f} it was {s} (bigger than the original)',
  'los JPG ya vienen comprimidos: probá calidad «Alta»': 'JPGs are already compressed: try “High” quality',
  'Abrir': 'Open', 'Quitar de la lista': 'Remove from list',
  'Listo: {n} convertida(s)': 'Done: {n} converted', '{n} salteada(s)': '{n} skipped', '{n} con error': '{n} failed',
  '¿Cambiar de idioma? La lista de imágenes se vacía.': 'Change language? The image list will be cleared.',
  'Instalar': 'Install', 'Instalando {x}…': 'Installing {x}…', 'Listo, ya podés descargar': 'Done, you can download now',
  'Falta {x} para las descargas. Al instalar aceptás sus licencias.': '{x} is required for downloads. Installing accepts their licenses.',
  'No se pudo instalar. Revisá tu conexión y probá de nuevo.': "Couldn't install. Check your connection and try again.",
  'Tu Windows no tiene winget. Instalá «Instalador de aplicación» desde Microsoft Store.': 'Your Windows has no winget. Install “App Installer” from the Microsoft Store.',
  'Actualizar': 'Update', 'Actualizando…': 'Updating…',
  'Hay una versión nueva de Lila: {v}': 'A new version of Lila is available: {v}',
  'Cerrá Lila y volvé a abrirla': 'Close Lila and open it again',
  'No pude verificar la actualización': "Couldn't verify the update",
  'No hay actualización disponible': 'No update available',
  'Esperá a que terminen las descargas': 'Wait for downloads to finish',
  'Ya se está actualizando': 'Already updating',
  'No se pudo actualizar. Probá de nuevo más tarde.': "Couldn't update. Try again later.",
  'Falta el link': 'Missing link',
  'Falta ffmpeg. Instalalo con el botón del aviso de arriba.': 'ffmpeg is missing. Install it with the button in the notice above.',
  'Ya no existe': 'It no longer exists', 'Pedido no permitido': 'Request not allowed',
  'No llegó ninguna imagen': 'No image received', 'Ese archivo no es una imagen que pueda leer': "I can't read that file as an image",
  'AVIF no tiene modo sin pérdida acá; usá WebP o PNG': 'AVIF has no lossless mode here; use WebP or PNG',
  'Es un PNG de 16 bits: WebP solo guarda 8 bits y perdería calidad. Elegí PNG.': '16-bit PNG: WebP only stores 8 bits and would lose quality. Choose PNG.',
  'Tiene más de 8 bits por color: WebP perdería calidad. Elegí PNG.': 'More than 8 bits per channel: WebP would lose quality. Choose PNG.',
  'Está en CMYK (de imprenta): pasarlo a RGB cambia colores. Lo dejo como está.': 'CMYK (print) image: converting to RGB changes colors. Left as is.',
  'Las animaciones solo van a WebP o PNG': 'Animations can only become WebP or PNG',
  'La verificación píxel a píxel falló; no guardé nada': 'Pixel-by-pixel check failed; nothing was saved',
};

function t(es, vars){
  let s = String(es ?? '');
  if (LANG === 'en') {
    const m = s.match(/^No pude abrirla \((.*)\)$/);
    s = m ? `Couldn't open it (${m[1]})` : (Object.hasOwn(EN, s) ? EN[s] : s);
  }
  if (vars) s = s.replace(/\{(\w+)\}/g, (all, k) => k in vars ? vars[k] : all);
  return s;
}

function translatePage(){
  document.documentElement.lang = LANG;
  if (LANG === 'es') return;
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walk.nextNode())) {
    if (n.parentElement.closest('script,style,code')) continue;
    const s = n.textContent.trim();
    if (s && Object.hasOwn(EN, s)) n.textContent = n.textContent.replace(s, () => EN[s]);
  }
  document.querySelectorAll('[title],[placeholder]').forEach(el => ['title','placeholder'].forEach(a => {
    const s = el.getAttribute(a); if (s && Object.hasOwn(EN, s)) el.setAttribute(a, EN[s]);
  }));
}
