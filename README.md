# PharOffice

A suite of Pharo desktop applications built on **Spec 2.0**.

The purpose of this project is to **prove that real, non-trivial desktop user
applications can be built with Spec 2.0 in Pharo** — multi-window apps with live
network I/O, object persistence, rich text and HTML rendering, all sharing a
common launcher and storage layer.

## PharOffice Storage

Shared persistence for the suite (`PharOffice-Storage`), built on **Soil** (object DB).
Supports **multiple named, self-contained databases** rather than one:

- **`PharOfficeStorage`** — registry/facade. `PharOfficeStorage core` (settings/accounts),
  `PharOfficeStorage mail` (email), or `databaseNamed: #whatever` — each lazily opened under
  `<image>/pharoffice-data/<name>/`.
- **`PharOfficeDatabase`** — wraps one Soil DB at `<dir>/db/`, with a sibling `<dir>/assets/`
  for **static files written to the filesystem alongside** the DB (attachments, images —
  `writeAsset:bytes:` / `readAssetBytes:`, so large blobs never bloat the object store).
  Transactions: `readOnlyDo:` / `commitDo:`; Dictionary-root helpers `at:` / `at:put:` /
  `at:ifAbsent:` / `at:ifAbsentPut:` / `removeKey:`.

`MailStore` persists `MailAccount` objects in the `core` DB (`announcer`/`folders` are
transient via `soilTransientInstVars`). **Soil must be the Windows-fixed fork branch**
`github://riverdusty/Soil:fix-1005-windows-writes/src` (the baseline references it) — plain
`main` does not support Windows writes.

## PharOffice Core

The shared foundation every app plugs into (`PharOffice-Core`):

- **`PharOfficeApplication`** — shared `SpApplication` base class for the suite's apps
  (e.g. `MailApplication` subclasses it).
- **`PharOfficeApp`** — descriptor for a registered app (key, name, description, icon, open block).
- **`PharOffice`** — the app registry. `PharOffice apps` lists everything registered;
  `PharOffice register:` / `unregister:` manage it; apps present in the image are
  auto-discovered (`registerBuiltInApps`).
- **`PharOfficeLauncher`** — a launcher window listing every app; double-click or *Open* to launch.
- **World menu** — `PharOffice class>>menuOn:` (a `<worldMenu>` pragma) adds a **PharOffice**
  entry to the Pharo top menu bar, with *Launcher…* plus one item per registered app, so any
  app opens in two clicks. `PharOffice openLauncher` opens the launcher directly.

Adding a new app to the suite = register a `PharOfficeApp` for it (or just have its
`SpApplication` present); it then appears in both the launcher and the World menu.

## PharOffice Mail

A POP3/SMTP email client (IMAP planned) with the classic three-pane layout:
account/folder tree · message list · message body — plus a compose window and an
account-setup dialog.

### Packages (`src/`, Tonel format)

| Package | Contents |
|---|---|
| `PharOffice-Mail-Model` | Domain + protocol backends. No UI. |
| `PharOffice-Mail-UI` | Spec 2.0 presenters + `MailApplication`. |
| `PharOffice-Mail-Tests` | Mail SUnit tests. |
| `PharOffice-Core` | Suite base, app registry, launcher, World menu. |
| `PharOffice-Core-Tests` | Registry SUnit tests. |
| `PharOffice-Storage` | Multi-database Soil persistence + filesystem assets. |
| `PharOffice-Storage-Tests` | Database + account-persistence SUnit tests. |
| `PharOffice-Web` | Reusable HTML→`Text` renderer (selectable text, inline images, clickable links). |
| `PharOffice-Web-Tests` | Renderer + HTTP/image-cache SUnit tests. |
| `PharOffice-Writer-Model` | Rich-text document model + codec + Soil-backed store. |
| `PharOffice-Writer-UI` | Spec 2.0 editor presenter + `WriterApplication`. |
| `PharOffice-Writer-Tests` | Writer SUnit tests. |
| `BaselineOfPharOffice` | Suite Metacello baseline (`Core`, `Mail`, `Writer`, `Web`, `Tests` groups). |

94 SUnit tests, all green.

### Model

- **`MailAccount`** — one mail account (identity + incoming/outgoing server config).
  Announces `MailFolderChanged` / `MailFoldersChanged` / `MailAccountStatusChanged`;
  network operations (`refresh`, `sendMessage:…`, `deleteItem:`) run on a background
  process and marshal results to the UI thread. STON-serialisable config.
- **`MailStore`** — collection of accounts, persisted to
  `<image>/pharoffice-mail-accounts.ston`.
- **`MailFolder`** / **`MailItem`** — a mailbox and a lazily-parsed message
  (wraps the image's `MailMessage` / `MIMEDocument`).
- **`MailComposer`** — builds an RFC-822 `MailMessage` (also `replyTo:from:`).
- **`Pop3Backend`** — read backend over `POP3Client` / `ZdcSecurePOP3Client`.
- **`SmtpSender`** — send over `SMTPClient` / `ZdcSecureSMTPClient` (SSL / STARTTLS / plain).
- **`ImapBackend`** — read backend over `IMAPClient` / `ZdcSecureIMAPClient` (lists server
  folders, `SELECT` + `FETCH` messages, `STORE`/`EXPUNGE` delete). The IMAP4rev1 client itself
  is built in **Pharo Core** (`Network-Protocols` / `Zodiac-Extra`) for upstream contribution —
  see `pharo-imap-contribution/`.

The read protocol is pluggable: `MailAccount>>backend` returns a `Pop3Backend` or
`ImapBackend` behind the same `fetchInto:` / `deleteItem:` interface.

### Design spine

Model announces, presenters subscribe. Same pattern as the EvilCorp IRC client.

## PharOffice Writer

A simplified-Word / Windows-Write style **rich text editor**. Toolbar for New /
Open / Save / Save As and paragraph alignment (left / centre / right / justify);
a second row for font family, size, **bold / italic / underline** and text colour;
an editable body; and a live word/character-count status bar.

### Which text substrate — two layers

- **Document model → Pharo `Text`** (a `String` + a `RunArray` of `TextAttribute`s:
  `TextEmphasis`, `TextColor`, `TextFontReference`, `TextAlignment`). This is the
  native rich-text model and what a document *is*. "RubText" is not a document
  class — Rubric edits a plain `Text`.
- **Editing surface → Rubric via `SpTextPresenter`.** The toolbar reaches the live
  `RubTextEditor` (`presenter withAdapterDo: [:a | a editor]`) and formats the
  selection with `editor applyAttribute:` — the same engine the code editor uses.

### Persistence — never store a live `Text`

A live `Text` carries `LogicalFont` / `TextColor` objects that Soil (and Fuel)
**cannot safely materialise** — reading one back can crash the image. So
**`WriterTextCodec`** converts a `Text` ⇄ a **portable plain-data form** (string +
run descriptors as symbols / ints / hex only), and *that* is what gets stored.
`WriterStore` keeps a document library in the Soil `#docs` database (with a Fuel
snapshot fallback); individual documents also save / open as Fuel **`.paw`** files
(`WriterDocument>>saveToFile:` / `class>>fromFile:`).

### ODF interchange (`.odt`)

Writer reads and writes native **OpenDocument `.odt`** via the
[Pharo OpenDocument (POD)](https://github.com/riverdusty/Pharo-OpenDocument) engine
— `.odt` is the **interchange** format, while `.paw`/Soil stay the internal library.
*Save as ODF…* calls `WriterDocument>>exportOdtTo:` (POD consumes the live `Text`
directly, mapping emphasis + colour to ODF spans). *Open ODF…* calls
`WriterDocument class>>openOdt:`, which uses POD's `asPharoText` for full formatting
when present and otherwise loads plain text — so Open works today and upgrades
automatically once that POD method lands. Font family, size and paragraph alignment
are round-trip gaps still being closed in the POD importer.

### Loading

```smalltalk
Metacello new
    baseline: 'PharOffice';
    repository: 'tonel://C:/Users/Admin/Documents/Claude/PharOffice/src';
    load.
PharOffice openLauncher.   "or use the PharOffice entry in the world menu bar"
MailApplication open.      "open an app directly"
WriterApplication open.    "the rich text editor"
```

### Building / editing live

The code is developed in a live Pharo image via SmalltalkGenie. `tools/genie.py`
is the batch driver; `tools/build_*.py` reproduce each package, and `tools/export.py`
re-writes Tonel. Screenshots via `PNGReadWriter putForm: … onFileNamed:`.
