Class {
	#name : 'WriterOdtTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Writer-Tests',
	#package : 'PharOffice-Writer-Tests'
}

{ #category : 'as yet unclassified' }
WriterOdtTest >> sampleDoc [

	| doc |
	doc := WriterDocument new title: 'Odt Sample'.
	doc setBody: ('The quick brown fox' asText
			 addAttribute: TextEmphasis bold from: 1 to: 3;
			 addAttribute: (TextColor color: Color red) from: 11 to: 15;
			 yourself).
	^ doc
]

{ #category : 'as yet unclassified' }
WriterOdtTest >> tempOdt [

	^ (FileLocator temp / ('writer-odt-' , UUID new asString36 , '.odt')) asFileReference
]

{ #category : 'as yet unclassified' }
WriterOdtTest >> testExportOdtToForcesOdtAndReturnsRef [

	| ref result |
	ref := self tempOdt.
	[
		result := self sampleDoc exportOdtTo: ref.
		self assert: result equals: ref asFileReference.
		self assert: ref extension equals: 'odt' ] ensure: [ ref ensureDelete ]
]

{ #category : 'as yet unclassified' }
WriterOdtTest >> testExportProducesValidOdtZip [

	| ref |
	ref := self tempOdt.
	[
		self sampleDoc exportOdtTo: ref.
		self assert: ref exists.
		self assert: ref size > 0.
		self assert: (ref binaryReadStreamDo: [ :s | s next: 2 ]) asArray equals: #( 80 75 ) "PK zip header" ] ensure: [
		ref ensureDelete ]
]

{ #category : 'as yet unclassified' }
WriterOdtTest >> testOpenOdtFallsBackToBasenameWhenUntitled [

	| ref doc |
	ref := self tempOdt.
	[
		PODTextDocument saveText: 'no title here' toFile: ref.
		doc := WriterDocument openOdt: ref.
		self assert: doc title equals: ref basenameWithoutExtension.
		self assert: doc plainText equals: 'no title here' ] ensure: [ ref ensureDelete ]
]

{ #category : 'as yet unclassified' }
WriterOdtTest >> testOpenOdtRoundTripsTextAndTitle [

	| ref doc |
	ref := self tempOdt.
	[
		self sampleDoc exportOdtTo: ref.
		doc := WriterDocument openOdt: ref.
		self assert: doc title equals: 'Odt Sample'.
		self assert: doc plainText equals: 'The quick brown fox'.
		self deny: doc isDirty.
		self assert: doc filePath isNil "ODF is interchange; internal .paw binding untouched" ] ensure: [ ref ensureDelete ]
]

{ #category : 'as yet unclassified' }
WriterOdtTest >> testPodCanReadWhatWriterWrote [

	| ref pod |
	ref := self tempOdt.
	[
		self sampleDoc exportOdtTo: ref.
		pod := PODDocument fromFile: ref.
		self assert: pod class equals: PODTextDocument.
		self assert: pod text equals: 'The quick brown fox'.
		self assert: pod metadata title equals: 'Odt Sample' ] ensure: [ ref ensureDelete ]
]
