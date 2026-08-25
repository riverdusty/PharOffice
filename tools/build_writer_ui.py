#!/usr/bin/env python3
"""PharOffice-Writer UI: a simplified Word / Windows-Write style rich text editor.

Document model = Pharo `Text`; editing surface = Rubric via `SpTextPresenter`.
Toolbar buttons drive the live `RubTextEditor` through `withAdapterDo:`/`editor`,
applying `TextAttribute`s to the selection (Bold/Italic/Underline, font family &
size, colour, paragraph alignment). Persistence goes through the plain-data
codec -> Soil docs library (+ Fuel `.paw` files).
"""
from genie import G

g = G()
PKG = "PharOffice-Writer-UI"

# --------------------------------------------------------------- fonts --------
g.klass("WriterFonts", "Object", PKG)
g.method("WriterFonts class", """ensureLoaded
	"Scan OS fonts once so the family list isn't just the two embedded faces."
	(FreeTypeFontProvider current families size < 10) ifTrue: [
		[ FreeTypeFontProvider current updateFromSystem ] on: Error do: [ :e | ] ]""")
g.method("WriterFonts class", """availableFamilies
	self ensureLoaded.
	^ ((FreeTypeFontProvider current families collect: [ :f | f familyName ])
		asSet asSortedCollection asArray)""")
g.method("WriterFonts class", """sizes
	^ #( 8 9 10 11 12 14 16 18 20 22 24 28 32 36 48 72 )""")
g.method("WriterFonts class", """defaultFamily
	^ TextStyle defaultFont familyName""")
g.method("WriterFonts class", """defaultSize
	^ 12""")
g.method("WriterFonts class", """namedColors
	"Ordered pairs name -> Color for the colour drop list."
	^ {
		'Automatic' -> Color black.
		'Black' -> Color black.
		'Gray' -> Color gray.
		'Red' -> Color red.
		'Orange' -> Color orange.
		'Yellow' -> (Color r: 0.85 g: 0.7 b: 0.0).
		'Green' -> (Color r: 0.0 g: 0.55 b: 0.0).
		'Teal' -> (Color r: 0.0 g: 0.5 b: 0.5).
		'Blue' -> Color blue.
		'Navy' -> (Color r: 0.1 g: 0.1 b: 0.5).
		'Purple' -> (Color r: 0.5 g: 0.0 b: 0.5) }""")

# ----------------------------------------------------------- application ------
g.klass("WriterApplication", "PharOfficeApplication", PKG, slots=["store"])
g.method("WriterApplication class", "appName\n\t^ 'Writer'")
g.method("WriterApplication class", """open
	^ self new run""")
g.method("WriterApplication", """run
	self start""")
g.method("WriterApplication", """store
	^ store ifNil: [ store := WriterStore default ]""")
g.method("WriterApplication", """store: aStore
	store := aStore""")
g.method("WriterApplication", """start
	(self instantiate: WriterPresenter) open""")

# ------------------------------------------------------------- presenter ------
g.klass("WriterPresenter", "SpPresenter", PKG, slots=[
    "document", "bodyText", "fontList", "sizeList", "colorList",
    "newButton", "openButton", "saveButton", "saveAsButton",
    "boldButton", "italicButton", "underlineButton",
    "alignLeftButton", "alignCenterButton", "alignRightButton", "alignJustifyButton",
    "statusLabel", "currentFamily", "currentSize", "suppressChange"])

g.method("WriterPresenter", """store
	^ self application store""")

g.method("WriterPresenter", """initializePresenters
	document := WriterDocument new.
	currentFamily := WriterFonts defaultFamily.
	currentSize := WriterFonts defaultSize.
	suppressChange := true.

	newButton := self newButton label: 'New'; help: 'New document'; yourself.
	openButton := self newButton label: 'Open…'; help: 'Open a .paw document'; yourself.
	saveButton := self newButton label: 'Save'; help: 'Save'; yourself.
	saveAsButton := self newButton label: 'Save As…'; help: 'Save As'; yourself.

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
			addLast: (self newLabel label: '') ;
			yourself) expand: false;
		add: (SpBoxLayout newLeftToRight
			spacing: 3;
			add: fontList expand: false;
			add: sizeList expand: false;
			add: boldButton expand: false;
			add: italicButton expand: false;
			add: underlineButton expand: false;
			add: (self newLabel label: '  Colour:') expand: false;
			add: colorList expand: false;
			add: (self newLabel label: '  ') expand: false;
			add: alignLeftButton expand: false;
			add: alignCenterButton expand: false;
			add: alignRightButton expand: false;
			add: alignJustifyButton expand: false;
			yourself) expand: false;
		add: bodyText;
		add: statusLabel expand: false;
		yourself""")

g.method("WriterPresenter", """connectPresenters
	newButton action: [ self newDocument ].
	openButton action: [ self openDocument ].
	saveButton action: [ self saveDocument ].
	saveAsButton action: [ self saveDocumentAs ].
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

g.method("WriterPresenter", """initializeWindow: aWindow
	aWindow
		title: 'PharOffice Writer';
		initialExtent: 860 @ 640.
	aWindow whenOpenedDo: [ self refreshTitle. bodyText takeKeyboardFocus ]""")

# --- editor access ------------------------------------------------------------
g.method("WriterPresenter", """bodyEditorDo: aBlock
	"Evaluate aBlock with the live RubTextEditor, if the widget is realised."
	bodyText withAdapterDo: [ :adapter |
		(adapter respondsTo: #editor) ifTrue: [
			| ed |
			ed := adapter editor.
			ed ifNotNil: [ aBlock value: ed ] ] ]""")

g.method("WriterPresenter", """afterFormat
	bodyText takeKeyboardFocus.
	self onTextChanged""")

# --- formatting ---------------------------------------------------------------
g.method("WriterPresenter", """toggleEmphasis: aSymbol
	self bodyEditorDo: [ :ed |
		| attr olds |
		attr := TextEmphasis perform: aSymbol.
		olds := ed emphasisHere.
		(olds anySatisfy: [ :o | (o isKindOf: TextEmphasis) and: [ o dominates: attr ] ])
			ifTrue: [ attr turnOff ].
		ed applyAttribute: attr ].
	self afterFormat""")

g.method("WriterPresenter", """applyFontFamily: aFamily
	currentFamily := aFamily.
	self applyCurrentFont""")

g.method("WriterPresenter", """applySize: aSize
	currentSize := aSize.
	self applyCurrentFont""")

g.method("WriterPresenter", """applyCurrentFont
	self bodyEditorDo: [ :ed |
		ed applyAttribute: (TextFontReference toFont: (LogicalFont familyName: currentFamily pointSize: currentSize)) ].
	self afterFormat""")

g.method("WriterPresenter", """applyColorNamed: aName
	| color |
	color := (WriterFonts namedColors detect: [ :a | a key = aName ] ifNone: [ nil ]) ifNotNil: [ :a | a value ].
	color ifNil: [ ^ self ].
	self bodyEditorDo: [ :ed | ed applyAttribute: (TextColor color: color) ].
	self afterFormat""")

g.method("WriterPresenter", """applyAlignment: aSymbol
	self bodyEditorDo: [ :ed |
		ed applyAttribute: (TextAlignment perform: aSymbol) ].
	self afterFormat""")

# --- text change / status -----------------------------------------------------
g.method("WriterPresenter", """onTextChanged
	suppressChange ifTrue: [ ^ self ].
	document setBody: bodyText text.
	document markDirty.
	self updateStatus.
	self refreshTitle""")

g.method("WriterPresenter", """updateStatus
	statusLabel label:
		'Words: ' , document wordCount printString ,
		'      Characters: ' , document characterCount printString ,
		(document isDirty ifTrue: [ '      • modified' ] ifFalse: [ '' ])""")

g.method("WriterPresenter", """refreshTitle
	self withWindowDo: [ :w |
		w title: 'PharOffice Writer  —  ' , document displayName ,
			(document isDirty ifTrue: [ ' •' ] ifFalse: [ '' ]) ]""")

# --- document lifecycle -------------------------------------------------------
g.method("WriterPresenter", """confirmDiscardIfDirty
	document isDirty ifFalse: [ ^ true ].
	^ UIManager default confirm: 'Discard unsaved changes to "' , document displayName , '"?'""")

g.method("WriterPresenter", """loadDocument: aDocument
	document := aDocument.
	suppressChange := true.
	bodyText text: document body.
	suppressChange := false.
	document markClean.
	self updateStatus.
	self refreshTitle""")

g.method("WriterPresenter", """newDocument
	self confirmDiscardIfDirty ifFalse: [ ^ self ].
	self loadDocument: WriterDocument new""")

g.method("WriterPresenter", """openDocument
	| dialog ref |
	self confirmDiscardIfDirty ifFalse: [ ^ self ].
	dialog := SpFileDialog newApplication: self application.
	dialog title: 'Open Document'; beOpenFile.
	ref := dialog openModal.
	ref ifNil: [ ^ self ].
	[ self loadDocument: (WriterDocument fromFile: ref) ]
		on: Error
		do: [ :e | UIManager default inform: 'Could not open document:' , String cr , (e messageText ifNil: [ e class name ]) ]""")

g.method("WriterPresenter", """syncDocumentFromEditor
	document setBody: bodyText text""")

g.method("WriterPresenter", """saveDocument
	self syncDocumentFromEditor.
	document filePath
		ifNil: [ ^ self saveDocumentAs ]
		ifNotNil: [ :ref |
			[ document saveToFile: ref ]
				on: Error
				do: [ :e | UIManager default inform: 'Save failed:' , String cr , (e messageText ifNil: [ e class name ]). ^ self ] ].
	self store save: document.
	self updateStatus.
	self refreshTitle""")

g.method("WriterPresenter", """saveDocumentAs
	| dialog ref |
	dialog := SpFileDialog newApplication: self application.
	dialog title: 'Save Document As'; beSaveFile.
	ref := dialog openModal.
	ref ifNil: [ ^ self ].
	ref := ref withExtension: 'paw'.
	document title: ref basenameWithoutExtension.
	document filePath: ref.
	self saveDocument""")

g.report()
