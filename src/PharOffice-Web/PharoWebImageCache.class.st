Class {
	#name : 'PharoWebImageCache',
	#superclass : 'Object',
	#classVars : [
		'Cache',
		'Lock'
	],
	#category : 'PharOffice-Web',
	#package : 'PharOffice-Web'
}

{ #category : 'as yet unclassified' }
PharoWebImageCache class >> at: aUrl put: aFormOrMarker [

	self lock critical: [ self cache at: aUrl put: aFormOrMarker ].
	^ aFormOrMarker
]

{ #category : 'as yet unclassified' }
PharoWebImageCache class >> cache [

	^ Cache ifNil: [ Cache := Dictionary new ]
]

{ #category : 'as yet unclassified' }
PharoWebImageCache class >> fetchAndCache: aUrl [

	| bytes form |
	bytes := PharoWebHttp getBytes: aUrl.
	form := bytes ifNotNil: [
			        [ ImageReadWriter formFromStream: bytes readStream ]
				        on: Error , UnrecognizedImageFormatError
				        do: [ :e | nil ] ].
	self at: aUrl put: (form ifNil: [ self missingMarker ]).
	^ form
]

{ #category : 'as yet unclassified' }
PharoWebImageCache class >> formForUrl: aUrl [

	| entry |
	entry := self rawAt: aUrl.
	entry ifNotNil: [
			^ entry == self missingMarker
				  ifTrue: [ nil ]
				  ifFalse: [ entry ] ].
	^ self fetchAndCache: aUrl
]

{ #category : 'as yet unclassified' }
PharoWebImageCache class >> lock [

	^ Lock ifNil: [ Lock := Mutex new ]
]

{ #category : 'as yet unclassified' }
PharoWebImageCache class >> missingMarker [

	^ #pharoWebMissingImage
]

{ #category : 'as yet unclassified' }
PharoWebImageCache class >> rawAt: aUrl [

	^ self lock critical: [ self cache at: aUrl ifAbsent: [ nil ] ]
]

{ #category : 'as yet unclassified' }
PharoWebImageCache class >> reset [

	self lock critical: [ Cache := Dictionary new ]
]

{ #category : 'as yet unclassified' }
PharoWebImageCache class >> size [

	^ self lock critical: [ self cache size ]
]
