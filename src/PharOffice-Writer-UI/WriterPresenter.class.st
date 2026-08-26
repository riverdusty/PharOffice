Class {
	#name : 'WriterPresenter',
	#superclass : 'SpPresenter',
	#instVars : [
		'document',
		'bodyText',
		'fontList',
		'sizeList',
		'colorList',
		'newButton',
		'openButton',
		'saveButton',
		'saveAsButton',
		'boldButton',
		'italicButton',
		'underlineButton',
		'alignLeftButton',
		'alignCenterButton',
		'alignRightButton',
		'alignJustifyButton',
		'openOdtButton',
		'saveOdtButton',
		'statusLabel',
		'currentFamily',
		'currentSize',
		'suppressChange'
	],
	#category : 'PharOffice-Writer-UI',
	#package : 'PharOffice-Writer-UI'
}

{ #category : 'as yet unclassified' }
WriterPresenter >> afterFormat [

	bodyText takeKeyboardFocus.
	self onTextChanged
]

{ #category : 'as yet unclassified' }
WriterPresenter >> applyAlignment: aSymbol [

	self bodyEditorDo: [ :ed | ed applyAttribute: (TextAlignment perform: aSymbol) ].
	self afterFormat
]

{ #category : 'as yet unclassified' }
WriterPresenter >> applyColorNamed: aName [

	| color |
	color := (WriterFonts namedColors detect: [ :a | a key = aName ] ifNone: [ nil ]) ifNotNil: [ :a | a value ].
	color ifNil: [ ^ self ].
	self bodyEditorDo: [ :ed | ed applyAttribute: (TextColor color: color) ].
	self afterFormat
]

{ #category : 'as yet unclassified' }
WriterPresenter >> applyCurrentFont [

	self bodyEditorDo: [ :ed |
		ed applyAttribute: (TextFontReference toFont: (LogicalFont familyName: currentFamily pointSize: currentSize)) ].
	self afterFormat
]

{ #category : 'as yet unclassified' }
WriterPresenter >> applyFontFamily: aFamily [

	currentFamily := aFamily.
	self applyCurrentFont
]

{ #category : 'as yet unclassified' }
WriterPresenter >> applySize: aSize [

	currentSize := aSize.
	self applyCurrentFont
]

{ #category : 'as yet unclassified' }
WriterPresenter >> bodyEditorDo: aBlock [
	"Evaluate aBlock with the live RubTextEditor, if the widget is realised."

	bodyText withAdapterDo: [ :adapter |
			(adapter respondsTo: #editor) ifTrue: [
					| ed |
					ed := adapter editor.
					ed ifNotNil: [ aBlock value: ed ] ] ]
]

{ #category : 'as yet unclassified' }
WriterPresenter >> confirmDiscardIfDirty [

	document isDirty ifFalse: [ ^ true ].
	^ UIManager default confirm: 'Discard unsaved changes to "' , document displayName , '"?'
]

{ #category : 'as yet unclassified' }
WriterPresenter >> connectPresenters [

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
	bodyText whenTextChangedDo: [ self onTextChanged ]
]

{ #category : 'as yet unclassified' }
WriterPresenter >> currentStyledText [
	"The styled Text actually shown in the editor (runs included).
	SpTextPresenter>>text gives only the plain string, so go to the editor."

	| txt |
	txt := nil.
	self bodyEditorDo: [ :ed | txt := ed text copy ].
	^ txt ifNil: [ bodyText text asText ]
]

{ #category : 'as yet unclassified' }
WriterPresenter >> defaultLayout [

	^ SpBoxLayout newTopToBottom
		  add: (SpBoxLayout newLeftToRight
				   spacing: 4;
				   add: newButton expand: false;
				   add: openButton expand: false;
				   add: saveButton expand: false;
				   add: saveAsButton expand: false;
				   add: (self newLabel label: '   ODF:') expand: false;
				   add: openOdtButton expand: false;
				   add: saveOdtButton expand: false;
				   addLast: (self newLabel label: '');
				   yourself)
		  expand: false;
		  add: (SpBoxLayout newLeftToRight
				   spacing: 4;
				   add: fontList expand: false;
				   add: sizeList expand: false;
				   add: (self newLabel label: ' ') expand: false;
				   add: boldButton width: 32;
				   add: italicButton width: 32;
				   add: underlineButton width: 32;
				   add: (self newLabel label: '   Colour:') expand: false;
				   add: colorList expand: false;
				   add: (self newLabel label: '   Align:') expand: false;
				   add: alignLeftButton width: 32;
				   add: alignCenterButton width: 32;
				   add: alignRightButton width: 32;
				   add: alignJustifyButton width: 32;
				   addLast: (self newLabel label: '');
				   yourself)
		  expand: false;
		  add: bodyText;
		  add: statusLabel expand: false;
		  yourself
]

{ #category : 'as yet unclassified' }
WriterPresenter >> initializePresenters [

	document := WriterDocument new.
	currentFamily := WriterFonts defaultFamily.
	currentSize := WriterFonts defaultSize.
	suppressChange := true.

	newButton := self newButton
		             label: 'New';
		             help: 'New document';
		             yourself.
	openButton := self newButton
		              label: 'Open…';
		              help: 'Open a .paw document';
		              yourself.
	saveButton := self newButton
		              label: 'Save';
		              help: 'Save';
		              yourself.
	saveAsButton := self newButton
		                label: 'Save As…';
		                help: 'Save As';
		                yourself.
	openOdtButton := self newButton
		                 label: 'Open ODF…';
		                 help: 'Open an OpenDocument .odt file';
		                 yourself.
	saveOdtButton := self newButton
		                 label: 'Save as ODF…';
		                 help: 'Export to an OpenDocument .odt file';
		                 yourself.

	fontList := self newDropList.
	fontList
		items: WriterFonts availableFamilies;
		display: [ :e | e ].
	sizeList := self newDropList.
	sizeList
		items: WriterFonts sizes;
		display: [ :e | e printString ].
	colorList := self newDropList.
	colorList
		items: (WriterFonts namedColors collect: [ :a | a key ]);
		display: [ :e | e ].

	boldButton := self newButton
		              label: 'B';
		              help: 'Bold';
		              yourself.
	italicButton := self newButton
		                label: 'I';
		                help: 'Italic';
		                yourself.
	underlineButton := self newButton
		                   label: 'U';
		                   help: 'Underline';
		                   yourself.

	alignLeftButton := self newButton
		                   label: 'L';
		                   help: 'Align left';
		                   yourself.
	alignCenterButton := self newButton
		                     label: 'C';
		                     help: 'Align center';
		                     yourself.
	alignRightButton := self newButton
		                    label: 'R';
		                    help: 'Align right';
		                    yourself.
	alignJustifyButton := self newButton
		                      label: 'J';
		                      help: 'Justify';
		                      yourself.

	bodyText := self newText.
	bodyText text: document body.

	statusLabel := self newLabel label: ''.

	fontList selectItem: currentFamily.
	sizeList selectItem: currentSize.
	colorList selectIndex: 1.
	suppressChange := false.
	self updateStatus
]

{ #category : 'as yet unclassified' }
WriterPresenter >> initializeWindow: aWindow [

	aWindow
		title: 'PharOffice Writer';
		initialExtent: 1000 @ 640.
	aWindow whenOpenedDo: [
			self refreshTitle.
			bodyText takeKeyboardFocus ]
]

{ #category : 'as yet unclassified' }
WriterPresenter >> loadDocument: aDocument [

	document := aDocument.
	suppressChange := true.
	bodyText text: document body.
	suppressChange := false.
	document markClean.
	self updateStatus.
	self refreshTitle
]

{ #category : 'as yet unclassified' }
WriterPresenter >> newDocument [

	self confirmDiscardIfDirty ifFalse: [ ^ self ].
	self loadDocument: WriterDocument new
]

{ #category : 'as yet unclassified' }
WriterPresenter >> onTextChanged [

	suppressChange ifTrue: [ ^ self ].
	document markDirty.
	self updateStatus.
	self refreshTitle
]

{ #category : 'as yet unclassified' }
WriterPresenter >> openDocument [

	| dialog ref |
	self confirmDiscardIfDirty ifFalse: [ ^ self ].
	dialog := SpFileDialog newApplication: self application.
	dialog
		title: 'Open Document';
		beOpenFile.
	ref := dialog openModal.
	ref ifNil: [ ^ self ].
	[ self loadDocument: (WriterDocument fromFile: ref) ]
		on: Error
		do: [ :e | UIManager default inform: 'Could not open document:' , String cr , (e messageText ifNil: [ e class name ]) ]
]

{ #category : 'as yet unclassified' }
WriterPresenter >> openOdt [

	| dialog ref |
	self confirmDiscardIfDirty ifFalse: [ ^ self ].
	dialog := SpFileDialog newApplication: self application.
	dialog
		title: 'Open ODF Document';
		beOpenFile.
	ref := dialog openModal.
	ref ifNil: [ ^ self ].
	[ self loadDocument: (WriterDocument openOdt: ref) ]
		on: Error
		do: [ :e | UIManager default inform: 'Could not open ODF:' , String cr , (e messageText ifNil: [ e class name ]) ]
]

{ #category : 'as yet unclassified' }
WriterPresenter >> refreshTitle [

	self withWindowDo: [ :w |
			w title: 'PharOffice Writer  —  ' , document displayName , (document isDirty
					 ifTrue: [ ' •' ]
					 ifFalse: [ '' ]) ]
]

{ #category : 'as yet unclassified' }
WriterPresenter >> saveDocument [

	self syncDocumentFromEditor.
	document filePath ifNil: [ ^ self saveDocumentAs ] ifNotNil: [ :ref |
			[ document saveToFile: ref ]
				on: Error
				do: [ :e |
						UIManager default inform: 'Save failed:' , String cr , (e messageText ifNil: [ e class name ]).
						^ self ] ].
	self store save: document.
	self updateStatus.
	self refreshTitle
]

{ #category : 'as yet unclassified' }
WriterPresenter >> saveDocumentAs [

	| dialog ref |
	dialog := SpFileDialog newApplication: self application.
	dialog
		title: 'Save Document As';
		beSaveFile.
	ref := dialog openModal.
	ref ifNil: [ ^ self ].
	ref := ref withExtension: 'paw'.
	document title: ref basenameWithoutExtension.
	document filePath: ref.
	self saveDocument
]

{ #category : 'as yet unclassified' }
WriterPresenter >> saveOdt [
	"Export the current document to an .odt (interchange). Does not change the
	internal filePath / .paw binding."

	| dialog ref |
	dialog := SpFileDialog newApplication: self application.
	dialog
		title: 'Save as ODF';
		beSaveFile.
	ref := dialog openModal.
	ref ifNil: [ ^ self ].
	ref := ref withExtension: 'odt'.
	self syncDocumentFromEditor.
	[ document exportOdtTo: ref ]
		on: Error
		do: [ :e |
				UIManager default inform: 'ODF export failed:' , String cr , (e messageText ifNil: [ e class name ]).
				^ self ].
	UIManager default inform: 'Exported to ' , ref basename
]

{ #category : 'as yet unclassified' }
WriterPresenter >> store [

	^ self application store
]

{ #category : 'as yet unclassified' }
WriterPresenter >> syncDocumentFromEditor [

	document setBody: self currentStyledText
]

{ #category : 'as yet unclassified' }
WriterPresenter >> toggleEmphasis: aSymbol [

	self bodyEditorDo: [ :ed |
			| attr olds |
			attr := TextEmphasis perform: aSymbol.
			olds := ed emphasisHere.
			(olds anySatisfy: [ :o | (o isKindOf: TextEmphasis) and: [ o dominates: attr ] ]) ifTrue: [ attr turnOff ].
			ed applyAttribute: attr ].
	self afterFormat
]

{ #category : 'as yet unclassified' }
WriterPresenter >> updateStatus [

	| s words |
	s := bodyText text asString.
	words := (s substrings: (String
			           with: Character space
			           with: Character tab
			           with: Character cr
			           with: Character lf)) size.
	statusLabel label: 'Words: ' , words printString , '      Characters: ' , s size printString , (document isDirty
			 ifTrue: [ '      • modified' ]
			 ifFalse: [ '' ])
]
