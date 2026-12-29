# Dependencies and provenance

- Runtime: browser-native APIs only (DataView, File, Blob, URL); no third-party JavaScript, fonts, images, external service, telemetry or embedded library identified in the reviewed HTML. System fonts are not distributed.
- Test-only: Node.js built-in modules, Python stdlib, ezdxf 1.4.3, and its PyPI dependencies. No dependency code shipped; each retained under its own upstream license. The dependency is a development test tool, not part of the converter.
- Format references in README are informational links, not bundled manuals.
- Both sample files were in the original user Library release and describe a synthetic polygon, not customer data.
- Existing HTML preserves project branding, no personal contact details or account/service configuration. Original archive is untouched.
- Project license: MIT (see LICENSE), approved by the copyright holder.


Installed wheel metadata examined in the isolated test environment (not included in the release):
| Package | Tested version | License metadata |
|---|---|---|
| ezdxf | 1.4.3 | MIT classifier; license file included upstream |
| numpy | 2.6.0 | BSD-3-Clause AND 0BSD AND MIT AND CC0-1.0 |
| fonttools | 4.69.1 | MIT |
| pyparsing | 3.3.4 | MIT |
| typing_extensions | 4.16.0 | PSF-2.0 |

These are test-environment observations, not a legal audit of transitive contents. No third-party code is redistributed.
