# IMAP client for Pharo — upstream contribution

An IMAP4rev1 client built as a sibling of the existing `POP3Client` / `SMTPClient`, intended
to be contributed to **`pharo-project/pharo`** via a fork + PR. Developed and tested live in a
Pharo 15 image; the offline test suite is green (9 tests).

## What's here (`src/`, Tonel)

| Package | Class | Role |
|---|---|---|
| `Network-Protocols` | `IMAPClient` | `ProtocolClient` subclass; tagged IMAP4rev1 with literal-aware response reading. |
| `Network-Protocols` | `IMAPResponse` | A tagged command result: status (`OK`/`NO`/`BAD`) + untagged lines. |
| `Network-Protocols` | `IMAPMailbox` | One `LIST` entry: name, hierarchy delimiter, flags (`pathComponents`, `isSelectable`). |
| `Network-Protocols` | `IMAPFetchResult` | One `FETCH` datum: seq, uid, flags, raw literal payload. |
| `Zodiac-Extra` | `ZdcSecureIMAPClient` | TLS variant over `ZdcSecureSocketStream`, **setting SNI** (`sslSession serverName:`) via `sniHost`. |
| `Network-Tests` | `IMAPClientTest` | 9 offline tests driven by a scripted mock stream. |
| `Network-Tests` | `IMAPMockStream` | Scripted server stream for the tests (no network). |

## Design notes

- **Transport hooks.** `IMAPClient` reads/writes through `readRawLine` / `readRawBytes:` /
  `writeCommand:` and builds its stream in `setupStream`, so `ZdcSecureIMAPClient` overrides
  just those. The base uses `SocketStream nextLine`/`next:`/`sendCommand:`; the TLS variant uses
  a `ZnLineReader` for lines (matching `ZdcSecurePOP3Client`) and raw `next:` for literals —
  which is safe because `ZnLineReader` does not over-read past a line.
- **Literals.** `readLogicalLine` assembles one logical line, inlining `{n}` literals by reading
  exactly `n` bytes, so `FETCH` bodies/headers parse correctly.
- **SNI.** The TLS client sets the TLS server name — required by SNI-only mail servers; the
  existing `ZdcSecurePOP3Client`/`ZdcSecureSMTPClient` omit it, which is a latent bug worth
  fixing in the same area.
- Verified live (TLS+SNI greeting + `CAPABILITY`) against a real IMAP server on port 993.

## Landing it upstream (needs GitHub auth — do in an interactive session)

1. Fork `pharo-project/pharo`, clone your fork, branch `add-imap-client`.
2. Copy each `src/<Package>/*.class.st` into the matching package directory in the Pharo repo.
3. Load your working image from the branch, run `IMAPClientTest`, ensure green; add class
   comments where Pharo's linter asks.
4. Commit, push, open a PR against `pharo-project/pharo` describing the new `IMAPClient`
   (and the SNI note for the Zodiac secure clients).

> This session could not open the PR itself: the GitHub connector is unauthenticated here, and
> forking `pharo-project/pharo` is a large clone. The files above are the ready-to-apply delta.
