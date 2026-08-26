#!/usr/bin/env python3
"""Wire Pharo OpenDocument (POD) into Writer: native .odt Save As + Open.
.odt is the interchange format; .paw/Soil remain the internal library.

- Export: PODTextDocument saveText:titled:toFile: (consumes a live Pharo Text).
- Import (interim, option b): PODDocument fromFile: -> plain `text`. When POD gains
  PODTextDocument>>asPharoText, openOdt: uses it automatically for full formatting.
"""
from genie import G

g = G()

# ============================ model (Writer-Model) ===========================
g.method("WriterDocument", """exportOdtTo: aReference
	"Write this document's styled body to an ODF .odt file via the POD engine.
	The model owns the POD call; the UI just supplies the path (already synced
	from the editor). ODF is interchange only -- filePath (the internal .paw)
	is left untouched."
	| ref |
	ref := aReference asFileReference.
	PODTextDocument
		saveText: body
		titled: (title ifNil: [ 'Untitled' ])
		toFile: ref.
	^ ref""")

g.method("WriterDocument class", """openOdt: aReference
	"Load an .odt into a WriterDocument. Uses POD's asPharoText (full formatting)
	when available, else falls back to plain text today -- so Open works now and
	upgrades automatically once PODTextDocument>>asPharoText lands."
	| ref pod title body doc |
	ref := aReference asFileReference.
	pod := PODDocument fromFile: ref.
	body := (pod respondsTo: #asPharoText)
		ifTrue: [ pod asPharoText ]
		ifFalse: [ pod text asText ].
	title := (pod metadata title ifNil: [ '' ]) ifEmpty: [ ref basenameWithoutExtension ].
	doc := self new.
	doc title: title.
	doc setBody: body.
	doc markClean.
	^ doc""")

# ============================ UI (Writer-UI) =================================
# Extend the presenter with two ODF toolbar buttons (methods preserved on redefine).
g.klass("WriterPresenter", "SpPresenter", "PharOffice-Writer-UI", slots=[
    "document", "bodyText", "fontList", "sizeList", "colorList",
    "newButton", "openButton", "saveButton", "saveAsButton",
    "boldButton", "italicButton", "underlineButton",
    "alignLeftButton", "alignCenterButton", "alignRightButton", "alignJustifyButton",
    "openOdtButton", "saveOdtButton",
    "statusLabel", "currentFamily", "currentSize", "suppressChange"])

g.method("WriterPresenter", """initializePresenters
	document := WriterDocument new.
	currentFamily := WriterFonts defaultFamily.
	currentSize := WriterFonts defaultSize.
	suppressChange := true.

	newButton := self newButton label: 'New'; help: 'New document'; yourself.
	openButton := self newButton label: 'Open…'; help: 'Open a .paw document'; yourself.
	saveButton := self newButton label: 'Save'; help: 'Save'; yourself.
	saveAsButton := self newButton label: 'Save As…'; help: 'Save As'; yourself.
	openOdtButton := self newButton label: 'Open ODF…'; help: 'Open an OpenDocument .odt file'; yourself.
	saveOdtButton := self newButton label: 'Save as ODF…'; help: 'Export to an OpenDocument .odt file'; yourself.

	fontList := self newDropList.
	fontList items: WriterFonts availableFamilies; display: [ :e | e ].
	sizeList := self newDropList.
	sizeList items: WriterFonts sizes; display: [ :e | e printString ].
	colorList := self newDropList.
	colorList items: (WriterFonts namedColors collect: [ :a | a key ]); display: [ :e | e ].

	boldButton := self newButton label: 'B'; help: 'Bold'; yourself.
	italicButton := self newButton label: 'I'; help: 'Italic'; yourself.
	underlineButton := self newButton label: 'U'; help: 'Underline'; yourself.

	alignLeftButton := self newButton label: 'Left'; help: 'Align left'; yourself.
	alignCenterButton := self newButton label: 'Center'; help: 'Align center'; yourself.
	alignRightButton := self newButton label: 'Right'; help: 'Align right'; yourself.
	alignJustifyButton := self newButton label: 'Justify'; help: 'Justify'; yourself.

	bodyText := self newText.
	bodyText text: document body.

	statusLabel := self newLabel label: ''.

	fontList selectItem: currentFamily.
	sizeList selectItem: currentSize.
	colorList selectIndex: 1.
	suppressChange := false.
	self updateStatus""")

g.method("WriterPresenter", """defaultLayout
	^ SpBoxLayout newTopToBottom
		add: (SpBoxLayout newLeftToRight
			spacing: 3;
			add: newButton expand: false;
			add: openButton expand: false;
			add: saveButton expand: false;
			add: saveAsButton expand: false;
			add: openOdtButton expand: false;
			add: saveOdtButton expand: false;
			add: (self newLabel label: '     Align:') expand: false;
			add: alignLeftButton expand: false;
			add: alignCenterButton expand: false;
			add: alignRightButton expand: false;
			add: alignJustifyButton expand: false;
			addLast: (self newLabel label: '');
			yourself) expand: false;
		add: (SpBoxLayout newLeftToRight
			spacing: 3;
			add: fontList expand: false;
			add: sizeList expand: false;
			add: (self newLabel label: ' ') expand: false;
			add: boldButton expand: false;
			add: italicButton expand: false;
			add: underlineButton expand: false;
			add: (self newLabel label: '     Colour:') expand: false;
			add: colorList expand: false;
			addLast: (self newLabel label: '');
			yourself) expand: false;
		add: bodyText;
		add: statusLabel expand: false;
		yourself""")

g.method("WriterPresenter", """initializeWindow: aWindow
	aWindow
		title: 'PharOffice Writer';
		initialExtent: 1000 @ 640.
	aWindow whenOpenedDo: [ self refreshTitle. bodyText takeKeyboardFocus ]""")

g.method("WriterPresenter", """connectPresenters
	newButton action: [ self newDocument ].
	openButton action: [ self openDocument ].
	saveButton action: [ self saveDocument ].
	saveAsButton action: [ self saveDocumentAs ].
	openOdtButton action: [ self openOdt ].
	saveOdtButton action: [ self saveOdt ].
	boldButton action: [ self toggleEmphasis: #bold ].
	italicButton action: [ self toggleEmphasis: #italic ].
	underlineButton action: [ self toggleEmphasis: #underlined ].
	alignLeftButton action: [ self applyAlignment: #leftFlush ].
	alignCenterButton action: [ self applyAlignment: #centered ].
	alignRightButton action: [ self applyAlignment: #rightFlush ].
	alignJustifyButton action: [ self applyAlignment: #justified ].
	fontList whenSelectedItemChangedDo: [ :fam | (suppressChange or: [ fam isNil ]) ifFalse: [ self applyFontFamily: fam ] ].
	sizeList whenSelectedItemChangedDo: [ :sz | (suppressChange or: [ sz isNil ]) ifFalse: [ self applySize: sz ] ].
	colorList whenSelectedItemChangedDo: [ :name | (suppressChange or: [ name isNil ]) ifFalse: [ self applyColorNamed: name ] ].
	bodyText whenTextChangedDo: [ self onTextChanged ]""")

g.method("WriterPresenter", """saveOdt
	"Export the current document to an .odt (interchange). Does not change the
	internal filePath / .paw binding."
	| dialog ref |
	dialog := SpFileDialog newApplication: self application.
	dialog title: 'Save as ODF'; beSaveFile.
	ref := dialog openModal.
	ref ifNil: [ ^ self ].
	ref := ref withExtension: 'odt'.
	self syncDocumentFromEditor.
	[ document exportOdtTo: ref ]
		on: Error
		do: [ :e | UIManager default inform: 'ODF export failed:' , String cr , (e messageText ifNil: [ e class name ]). ^ self ].
	UIManager default inform: 'Exported to ' , ref basename""")

g.method("WriterPresenter", """openOdt
	| dialog ref |
	self confirmDiscardIfDirty ifFalse: [ ^ self ].
	dialog := SpFileDialog newApplication: self application.
	dialog title: 'Open ODF Document'; beOpenFile.
	ref := dialog openModal.
	ref ifNil: [ ^ self ].
	[ self loadDocument: (WriterDocument openOdt: ref) ]
		on: Error
		do: [ :e | UIManager default inform: 'Could not open ODF:' , String cr , (e messageText ifNil: [ e class name ]) ]""")

g.report()
