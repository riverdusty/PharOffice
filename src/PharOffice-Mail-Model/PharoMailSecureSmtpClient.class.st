Class {
	#name : 'PharoMailSecureSmtpClient',
	#superclass : 'ZdcSecureSMTPClient',
	#instVars : [
		'sniHost'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
PharoMailSecureSmtpClient >> setupStreamForSSL [

	| s |
	s := ZdcSecureSocketStream openConnectionToHost: self host port: self port.
	sniHost ifNotNil: [ :h | s sslSession serverName: h ].
	s connect.
	self stream: s.
	self logVerbose: 'SSL Connect OK (SNI: ' , (sniHost ifNil: [ '-' ]) , ').'.
	self checkResponse
]

{ #category : 'as yet unclassified' }
PharoMailSecureSmtpClient >> sniHost [

	^ sniHost
]

{ #category : 'as yet unclassified' }
PharoMailSecureSmtpClient >> sniHost: aString [

	sniHost := aString
]

{ #category : 'as yet unclassified' }
PharoMailSecureSmtpClient >> startTLS [

	(self stream respondsTo: #sslSession) ifTrue: [ sniHost ifNotNil: [ :h | self stream sslSession serverName: h ] ].
	^ super startTLS
]

{ #category : 'as yet unclassified' }
PharoMailSecureSmtpClient >> stream: aStream [

	super stream: aStream.
	lineReader ifNotNil: [ lineReader limit: 67108864 ]
]
