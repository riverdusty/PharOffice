#!/usr/bin/env python3
"""Fixes after live testing:
1. SpTextPresenter>>text returns only the PLAIN string; the styled runs live in
   the Rubric editor's own `text`. Read styled content from the editor.
2. Toolbar was wider than the window -> alignment buttons fell off the edge.
   Reflow: row 1 = file actions + alignment; row 2 = font/size/emphasis/colour.
"""
from genie import G

g = G()

# --- read the *styled* text from the live editor -----------------------------
g.method("WriterPresenter", """currentStyledText
	"The styled Text actually shown in the editor (runs included).
	SpTextPresenter>>text gives only the plain string, so go to the editor."
	| txt |
	txt := nil.
	self bodyEditorDo: [ :ed | txt := ed text copy ].
	^ txt ifNil: [ bodyText text asText ]""")

g.method("WriterPresenter", """syncDocumentFromEditor
	document setBody: self currentStyledText""")

g.method("WriterPresenter", """onTextChanged
	suppressChange ifTrue: [ ^ self ].
	document markDirty.
	self updateStatus.
	self refreshTitle""")

g.method("WriterPresenter", """updateStatus
	| s words |
	s := bodyText text asString.
	words := (s substrings: (String with: Character space with: Character tab with: Character cr with: Character lf)) size.
	statusLabel label:
		'Words: ' , words printString ,
		'      Characters: ' , s size printString ,
		(document isDirty ifTrue: [ '      • modified' ] ifFalse: [ '' ])""")

# --- reflow the toolbar so nothing falls off the right edge -------------------
g.method("WriterPresenter", """defaultLayout
	^ SpBoxLayout newTopToBottom
		add: (SpBoxLayout newLeftToRight
			spacing: 3;
			add: newButton expand: false;
			add: openButton expand: false;
			add: saveButton expand: false;
			add: saveAsButton expand: false;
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

g.report()
