Class {
	#name : 'PharoMailSecurePop3Client',
	#superclass : 'ZdcSecurePOP3Client',
	#instVars : [
		'sniHost'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
PharoMailSecurePop3Client >> setupStreamForSSL [

	| s |
	s := ZdcSecureSocketStream openConnectionToHost: self host port: self port.
	sniHost ifNotNil: [ :h | s sslSession serverName: h ].
	s connect.
	self stream: s.
	self logVerbose: 'SSL Connect OK (SNI: ' , (sniHost ifNil: [ '-' ]) , ').'
]

{ #category : 'as yet unclassified' }
PharoMailSecurePop3Client >> sniHost [

	^ sniHost
]

{ #category : 'as yet unclassified' }
PharoMailSecurePop3Client >> sniHost: aString [

	sniHost := aString
]

{ #category : 'as yet unclassified' }
PharoMailSecurePop3Client >> stream: aStream [

	super stream: aStream.
	lineReader ifNotNil: [ lineReader limit: 67108864 ]
]
