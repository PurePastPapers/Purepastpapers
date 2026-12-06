PDF.js 6.5.438 (pdfjs-dist on npm, Apache-2.0).

Paper-answer attachments lazily load the unmodified files from `legacy/build/pdf.min.mjs`
and `legacy/build/pdf.worker.min.mjs`. This build includes the compatibility shims for
older browsers. Its matching worker uses the same version and build.

The existing modern filenames still serve any open tabs running the previous loader.
