# Staging verification (2026-12-29)

- Original source archive CRC checked; SHA256 4f3a5e77de5df938d2d34dd9ef2db4c81139b49bcedff629be7cb7af15b2be1e.
- HTML byte-identical; SHA256 3eb4894bb5a267c20da13c0874e44fa0e7a8333c37166e0139d150779bbdc3f8.
- Node.js 24.21.0, Python 3.14.7, ezdxf 1.4.3.
- python -B -m unittest discover -s tests -q: 20 tests, OK.
- node --check tests/run.cjs: OK.
- Synthetic test polygon and its supplied DXF agree; two closed rings (100 x 100, 60 x 60).
- Rejected malformed header/record lengths, invalid layer injection, all-null and unsupported shape; tested Z, M, multipart separation, flattening.
- Offline runtime static checks: no external resource references or network calls identified; dynamic conversion tested in Node VM, not actual browser UI.
- ezdxf returned no audit errors/fixes for generated valid DXF. Deprecation warnings from pyparsing/ezdxf did not prevent tests.
- No real client layers, AutoCAD runtime, actual browser drag/drop/download, CRS accuracy or massive-file stress test used.
- MIT was approved by the copyright holder after testing; only license/documentation metadata was adjusted. No functional changes or test reruns.
