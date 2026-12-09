const pageMedia = /^\/recitation\/v1\/(al-hadr\/juz|para\/para)-(0[1-9]|[12]\d|30)\.m4a$/;

// null: ignore unsupported Range header; false: valid but unsatisfiable.
export function parseRange(value, size) {
  const r = /^bytes=(\d*)-(\d*)$/i.exec(value || '');
  if (!r || (!r[1] && !r[2])) return null;
  if (!r[1]) {
    if (+r[2] === 0) return false;
    const length = Math.min(+r[2], size);
    return { offset: size - length, length };
  }
  const offset = Number(r[1]);
  const end = r[2] ? Math.min(Number(r[2]), size - 1) : size - 1;
  return offset >= size || end < offset ? false : { offset, length: end - offset + 1 };
}

function headersFor(obj) {
  const headers = new Headers();
  obj.writeHttpMetadata(headers);
  headers.set('Content-Type', 'audio/mp4');
  headers.set('ETag', obj.httpEtag);
  headers.set('Last-Modified', obj.uploaded.toUTCString());
  headers.set('Accept-Ranges', 'bytes');
  headers.set('Cache-Control', 'public, max-age=86400, immutable');
  headers.set('X-Content-Type-Options', 'nosniff');
  return headers;
}

export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname;
    if (!path.startsWith('/recitation/')) return env.ASSETS.fetch(request);
    const id = pageMedia.exec(path);
    if (!id) return new Response(null, { status: 404 });
    const method = request.method;
    if (method !== 'GET' && method !== 'HEAD')
      return new Response(null, { status: 405, headers: { Allow: 'GET, HEAD' } });
    const bucket = env.HADHR_AUDIO;
    if (!bucket) return new Response(null, { status: 503 });
    const key = 'hadhr/v1/' + id[1] + '-' + id[2] + '.m4a';
    const rawRange = method === 'GET' ? request.headers.get('Range') : null;
    const ifNone = request.headers.get('If-None-Match');
    let meta, range;
    if (method === 'HEAD' || rawRange || ifNone) {
      meta = await bucket.head(key);
      if (!meta) return new Response(null, { status: 404 });
      const headers = headersFor(meta);
      if (ifNone?.split(',').some(tag => tag.trim().replace(/^W\//, '') === meta.httpEtag || tag.trim() === '*'))
        return new Response(null, { status: 304, headers });
      if (method === 'HEAD') {
        headers.set('Content-Length', String(meta.size));
        return new Response(null, { headers });
      }
      const ifRange = request.headers.get('If-Range');
      if (!ifRange || ifRange === meta.httpEtag || ifRange === headers.get('Last-Modified'))
        range = parseRange(rawRange, meta.size);
      if (range === false) {
        headers.set('Content-Range', 'bytes */' + meta.size);
        headers.set('Cache-Control', 'no-store');
        return new Response(null, { status: 416, headers });
      }
    }
    const obj = range ? await bucket.get(key, { range }) : await bucket.get(key);
    if (!obj) return new Response(null, { status: 404 });
    const headers = headersFor(obj);
    if (range) {
      headers.set('Content-Range', 'bytes ' + range.offset + '-' + (range.offset + range.length - 1) + '/' + obj.size);
      headers.set('Content-Length', String(range.length));
    } else {
      headers.set('Content-Length', String(obj.size));
    }
    return new Response(obj.body, { status: range ? 206 : 200, headers });
  },
};
