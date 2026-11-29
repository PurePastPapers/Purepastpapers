const encoder = new TextEncoder();
const decoder = new TextDecoder();
export const MAX_JPEG_BYTES = 1024 * 1024;
export const MAX_BODY_BYTES = 4 * Math.ceil(MAX_JPEG_BYTES / 3) + 48000;
export const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
export const identifier = /^[!-~]{1,200}$/;
export const requestKey = /^[0-9a-f]{64}$/;

function decodeBase64(value: string) {
  return Uint8Array.from(atob(value), character => character.charCodeAt(0));
}

function encodeBase64(bytes: Uint8Array) {
  let binary = '';
  for (let offset = 0; offset < bytes.length; offset += 8192) {
    binary += String.fromCharCode(...bytes.subarray(offset, offset + 8192));
  }
  return btoa(binary);
}

export function sessionIdFromVerifiedToken(authorization: string): string | null {
  try {
    const payload = authorization.slice(7).split('.')[1];
    if (!payload) return null;
    const parsed = JSON.parse(decoder.decode(decodeBase64(payload.replace(/-/g, '+').replace(/_/g, '/'))));
    return typeof parsed.session_id === 'string' && uuid.test(parsed.session_id) ? parsed.session_id : null;
  } catch {
    return null;
  }
}

export async function readBoundedJSON(request: Request): Promise<unknown> {
  const reader = request.body?.getReader();
  if (!reader) throw new Error('Empty body');
  const utf8 = new TextDecoder('utf-8', { fatal: true });
  let body = '';
  let bytes = 0;
  while (true) {
    const { done, value } = await reader.read();
    if (done) return JSON.parse(body + utf8.decode());
    bytes += value.byteLength;
    if (bytes > MAX_BODY_BYTES) {
      await reader.cancel();
      throw new RangeError('Large body');
    }
    body += utf8.decode(value, { stream: true });
  }
}

export type ImageInput = { dataUrl: string; width: number; height: number };

// Canvas JPEGs are single baseline or progressive images. Remove APP and comment
// segments before passing the answer pixels to the model.
export function answerImage(value: unknown): ImageInput | null {
  if (!value || typeof value !== 'object') return null;
  const { dataUrl, width, height } = value as ImageInput;
  const prefix = 'data:image/jpeg;base64,';
  if (!Number.isInteger(width) || !Number.isInteger(height) || width < 1 || height < 1 ||
      width > 4096 || height > 4096 || width * height > 4_000_000 ||
      typeof dataUrl !== 'string' || !dataUrl.startsWith(prefix) ||
      dataUrl.length > prefix.length + 4 * Math.ceil(MAX_JPEG_BYTES / 3)) return null;

  try {
    const encoded = dataUrl.slice(prefix.length);
    if (!/^[A-Za-z0-9+/]+={0,2}$/.test(encoded) || encoded.length % 4 !== 0) return null;
    const bytes = decodeBase64(encoded);
    if (bytes.length > MAX_JPEG_BYTES || bytes[0] !== 0xff || bytes[1] !== 0xd8 ||
        bytes.at(-2) !== 0xff || bytes.at(-1) !== 0xd9) return null;
    const clean = new Uint8Array(bytes.length);
    clean.set(bytes.subarray(0, 2));
    let length = 2;
    let frameFound = false;
    let scanFound = false;
    let offset = 2;
    while (offset < bytes.length) {
      const start = offset;
      if (bytes[offset++] !== 0xff) return null;
      while (bytes[offset] === 0xff) offset++;
      const marker = bytes[offset++];
      if (marker === 0xd9) {
        if (!frameFound || !scanFound || offset !== bytes.length) return null;
        clean.set(bytes.subarray(start, offset), length);
        return { dataUrl: prefix + encodeBase64(clean.subarray(0, length + offset - start)), width, height };
      }
      const segmentLength = bytes[offset] * 256 + bytes[offset + 1];
      const end = offset + segmentLength;
      if (!Number.isFinite(segmentLength) || segmentLength < 2 || end >= bytes.length) return null;
      if (marker === 0xc0 || marker === 0xc2) {
        if (frameFound || segmentLength < 11 || bytes[offset + 2] !== 8 ||
            bytes[offset + 3] * 256 + bytes[offset + 4] !== height ||
            bytes[offset + 5] * 256 + bytes[offset + 6] !== width) return null;
        frameFound = true;
      } else if (marker === 0xda) {
        if (!frameFound || segmentLength < 8) return null;
        // Copy the entire scan once we know where the next segment begins.
        let scanEnd = end;
        while (scanEnd + 1 < bytes.length) {
          const next = bytes[scanEnd + 1];
          if (bytes[scanEnd] !== 0xff) {
            scanEnd++;
          } else if (next === 0 || (next >= 0xd0 && next <= 0xd7)) {
            scanEnd += 2;
          } else {
            break;
          }
        }
        if (scanEnd <= end) return null;
        clean.set(bytes.subarray(start, scanEnd), length);
        length += scanEnd - start;
        offset = scanEnd;
        scanFound = true;
        continue;
      } else if (marker !== 0xc4 && marker !== 0xdb && marker !== 0xdd &&
                 marker !== 0xfe && !(marker >= 0xe0 && marker <= 0xef)) {
        return null;
      }
      if (marker !== 0xfe && !(marker >= 0xe0 && marker <= 0xef)) {
        clean.set(bytes.subarray(start, end), length);
        length += end - start;
      }
      offset = end;
    }
    return null;
  } catch {
    return null;
  }
}

export async function cacheCrypto(apiKey: string) {
  const encryption = await crypto.subtle.importKey(
    'raw', await crypto.subtle.digest('SHA-256', encoder.encode('PPP marking encryption\n' + apiKey)),
    'AES-GCM', false, ['encrypt', 'decrypt'],
  );
  const signing = await crypto.subtle.importKey(
    'raw', encoder.encode('PPP marking request\n' + apiKey), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign'],
  );
  return {
    async key(parts: unknown[]) {
      const signature = await crypto.subtle.sign('HMAC', signing, encoder.encode(JSON.stringify(parts)));
      return Array.from(new Uint8Array(signature), byte => byte.toString(16).padStart(2, '0')).join('');
    },
    async encrypt(key: string, value: unknown) {
      const iv = crypto.getRandomValues(new Uint8Array(12));
      const cipher = await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData: encoder.encode(key) }, encryption, encoder.encode(JSON.stringify(value)));
      return encodeBase64(iv) + '.' + encodeBase64(new Uint8Array(cipher));
    },
    async decrypt<T>(key: string, value: string): Promise<T> {
      const [iv, cipher] = value.split('.');
      const plain = await crypto.subtle.decrypt(
        { name: 'AES-GCM', iv: decodeBase64(iv), additionalData: encoder.encode(key) }, encryption, decodeBase64(cipher),
      );
      return JSON.parse(decoder.decode(plain));
    },
  };
}
