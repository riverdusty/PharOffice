Class {
	#name : 'Pop3Backend',
	#superclass : 'Object',
	#instVars : [
		'account'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
Pop3Backend class >> on: anAccount [

	^ self new
		  account: anAccount;
		  yourself
]

{ #category : 'as yet unclassified' }
Pop3Backend >> account [

	^ account
]

{ #category : 'as yet unclassified' }
Pop3Backend >> account: anAccount [

	account := anAccount
]

{ #category : 'as yet unclassified' }
Pop3Backend >> deleteItem: aMailItem [

	| client |
	aMailItem uid ifNil: [ ^ self ].
	client := self openClient.
	[
		client deleteMessage: aMailItem uid.
		client quit ] ensure: [
			[ client close ]
				on: Error
				do: [ :e |  ] ]
]

{ #category : 'as yet unclassified' }
Pop3Backend >> diagnose [

	^ String streamContents: [ :out |
			  | client count |
			  out
				  nextPutAll: 'Connecting to ';
				  nextPutAll: account incomingHost;
				  nextPut: $:;
				  print: account incomingPort;
				  nextPutAll: ' security=';
				  print: account incomingSecurity;
				  cr.
			  [
				  client := self openClient.
				  out
					  nextPutAll: 'Login OK. Greeting/last: ';
					  nextPutAll: client lastResponse;
					  cr.
				  count := client messageCount.
				  out
					  nextPutAll: 'STAT OK. messageCount=';
					  print: count;
					  cr.
				  client quit ]
				  on: Error
				  do: [ :e |
						  out
							  nextPutAll: 'FAILED: ';
							  nextPutAll: e class name;
							  nextPutAll: ' -> ';
							  nextPutAll: (e messageText ifNil: [ '' ]);
							  cr ].
			  [ client ifNotNil: [ client close ] ]
				  on: Error
				  do: [ :e2 |  ] ]
]

{ #category : 'as yet unclassified' }
Pop3Backend >> fetchBodyFor: aMailItem [

	^ aMailItem
]

{ #category : 'as yet unclassified' }
Pop3Backend >> fetchInto: aFolder [

	| client count items |
	client := self openClient.
	items := OrderedCollection new.
	[
		count := client messageCount.
		count to: 1 by: -1 do: [ :n |
				| raw item |
				raw := client retrieveMessage: n.
				item := (raw isKindOf: MailMessage)
					        ifTrue: [ MailItem fromMailMessage: raw ]
					        ifFalse: [ MailItem fromRawSource: raw asString ].
				item uid: n.
				items add: item ].
		client quit ] ensure: [
			[ client close ]
				on: Error
				do: [ :e |  ] ].
	aFolder items: items.
	^ items
]

{ #category : 'as yet unclassified' }
Pop3Backend >> openClient [

	| client addr |
	account incomingSecurity = #none ifTrue: [
			client := POP3Client openOnHostNamed: account incomingHost port: account incomingPort.
			client loginUser: account incomingUser password: account incomingPassword.
			^ client ].
	addr := NetNameResolver addressForName: account incomingHost timeout: 30.
	(addr isNil or: [ addr = SocketAddress zero ]) ifTrue: [ ^ self error: 'Cannot resolve ' , account incomingHost ].
	client := PharoMailSecurePop3Client new.
	client sniHost: account incomingHost.
	client openOnHost: addr port: account incomingPort.
	client loginUser: account incomingUser password: account incomingPassword.
	^ client
]
