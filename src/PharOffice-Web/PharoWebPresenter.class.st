Class {
	#name : 'PharoWebPresenter',
	#superclass : 'SpPresenter',
	#instVars : [
		'textPresenter',
		'linkHandler',
		'currentHtml',
		'inlineImagesBlock'
	],
	#category : 'PharOffice-Web',
	#package : 'PharOffice-Web'
}

{ #category : 'as yet unclassified' }
PharoWebPresenter class >> openOn: aHtmlString [

	| p |
	p := self new.
	p open.
	p renderHtml: aHtmlString.
	^ p
]

{ #category : 'as yet unclassified' }
PharoWebPresenter >> defaultLayout [

	^ SpBoxLayout newTopToBottom
		  add: textPresenter;
		  yourself
]

{ #category : 'as yet unclassified' }
PharoWebPresenter >> initializePresenters [

	textPresenter := self newText.
	textPresenter beNotEditable
]

{ #category : 'as yet unclassified' }
PharoWebPresenter >> initializeWindow: aWindow [

	aWindow
		title: 'PharOffice Web';
		initialExtent: 800 @ 600
]

{ #category : 'as yet unclassified' }
PharoWebPresenter >> linkHandler: aBlock [

	linkHandler := aBlock
]

{ #category : 'as yet unclassified' }
PharoWebPresenter >> loadImagesFor: aHtmlString [

	(aHtmlString isNil or: [ (aHtmlString includesSubstring: '<img') not ]) ifTrue: [ ^ self ].
	[
		| cids full |
		cids := [ inlineImagesBlock ifNil: [ Dictionary new ] ifNotNil: [ inlineImagesBlock value ] ]
			        on: Error
			        do: [ :e | Dictionary new ].
		full := PharoHtmlTextRenderer
			        render: aHtmlString
			        onLink: [ :u | self openLink: u ]
			        loadImages: true
			        cids: cids.
		UIManager default defer: [ currentHtml == aHtmlString ifTrue: [ textPresenter text: full ] ] ]
		forkAt: Processor userBackgroundPriority
		named: 'html images'
]

{ #category : 'as yet unclassified' }
PharoWebPresenter >> openLink: aUrl [

	linkHandler ifNotNil: [ :h | ^ h value: aUrl ].
	PharoHtmlTextRenderer openExternally: aUrl
]

{ #category : 'as yet unclassified' }
PharoWebPresenter >> renderHtml: aHtmlString [

	currentHtml := aHtmlString.
	textPresenter text: (PharoHtmlTextRenderer
			 render: aHtmlString
			 onLink: [ :u | self openLink: u ]
			 loadImages: false
			 cids: nil).
	self loadImagesFor: aHtmlString
]

{ #category : 'as yet unclassified' }
PharoWebPresenter >> renderHtml: aHtmlString inlineImages: aBlock [

	inlineImagesBlock := aBlock.
	self renderHtml: aHtmlString
]

{ #category : 'as yet unclassified' }
PharoWebPresenter >> renderWidth [

	^ 700
]
