Class {
	#name : 'ImapBackend',
	#superclass : 'Object',
	#instVars : [
		'account'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
ImapBackend class >> on: anAccount [

	^ self new
		  account: anAccount;
		  yourself
]

{ #category : 'as yet unclassified' }
ImapBackend >> account [

	^ account
]

{ #category : 'as yet unclassified' }
ImapBackend >> account: anAccount [

	account := anAccount
]

{ #category : 'as yet unclassified' }
ImapBackend >> deleteItem: aMailItem [

	| client |
	aMailItem uid ifNil: [ ^ self ].
	client := self openClient.
	[
		client select: (self imapNameFor: aMailItem folder).
		client deleteMessage: 'UID ' , aMailItem uid printString ] ensure: [
			[
				client logout.
				client close ]
				on: Error
				do: [ :e |  ] ]
]

{ #category : 'as yet unclassified' }
ImapBackend >> diagnose [

	^ String streamContents: [ :out |
			  | client boxes count |
			  out
				  nextPutAll: 'Connecting to ';
				  nextPutAll: account incomingHost;
				  nextPut: $:;
				  print: account incomingPort;
				  nextPutAll: ' (IMAP, security=';
				  print: account incomingSecurity;
				  nextPutAll: ')';
				  cr.
			  [
				  client := self openClient.
				  out
					  nextPutAll: 'Login OK. Capabilities: ';
					  nextPutAll: (' ' join: client capabilities);
					  cr.
				  boxes := client mailboxes.
				  out
					  nextPutAll: 'LIST OK — ';
					  print: boxes size;
					  nextPutAll: ' mailboxes:';
					  cr.
				  boxes do: [ :b |
						  out
							  nextPutAll: '  ';
							  nextPutAll: b name;
							  nextPutAll: (b isSelectable
									   ifTrue: [ '' ]
									   ifFalse: [ '  (\Noselect)' ]);
							  cr ].
				  count := client select: 'INBOX'.
				  out
					  nextPutAll: 'SELECT INBOX OK — ';
					  print: count;
					  nextPutAll: ' messages';
					  cr.
				  client logout ]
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
ImapBackend >> fetchBodyFor: aMailItem [

	^ aMailItem
]

{ #category : 'as yet unclassified' }
ImapBackend >> fetchFolders [

	| client boxes |
	client := self openClient.
	[ boxes := client mailboxes ] ensure: [
			[
				client logout.
				client close ]
				on: Error
				do: [ :e |  ] ].
	^ boxes
]

{ #category : 'as yet unclassified' }
ImapBackend >> fetchInto: aFolder [

	| client count existingUids results |
	client := self openClient.
	[
		count := client select: (self imapNameFor: aFolder).
		count > 0 ifTrue: [
				existingUids := (aFolder items collect: [ :i | i uid ]) asSet.
				aFolder items isEmpty
					ifTrue: [ "first load — most recent page by sequence number"
							| lo |
							lo := count - self fetchLimit + 1 max: 1.
							results := client fetch: lo printString , ':' , count printString items: '(UID FLAGS BODY.PEEK[])' ]
					ifFalse: [ "incremental — only UIDs above the highest we already hold"
							| maxUid |
							maxUid := (aFolder items collect: [ :i | i uid ifNil: [ 0 ] ]) max.
							results := client uidFetch: (maxUid + 1) printString , ':*' items: '(UID FLAGS BODY.PEEK[])' ].
				results do: [ :fr |
						(fr uid notNil and: [ (existingUids includes: fr uid) not ]) ifTrue: [
								| item |
								item := MailItem fromRawSource: (fr rawData ifNil: [ '' ]).
								item uid: fr uid.
								item seen: fr isSeen.
								aFolder addItem: item ] ] ] ] ensure: [
			[
				client logout.
				client close ]
				on: Error
				do: [ :e |  ] ].
	^ aFolder items
]

{ #category : 'as yet unclassified' }
ImapBackend >> fetchLimit [

	^ 50
]

{ #category : 'as yet unclassified' }
ImapBackend >> imapNameFor: aFolder [

	^ aFolder name
]

{ #category : 'as yet unclassified' }
ImapBackend >> openClient [

	| client addr |
	addr := NetNameResolver addressForName: account incomingHost timeout: 30.
	(addr isNil or: [ addr = SocketAddress zero ]) ifTrue: [ ^ self error: 'Cannot resolve ' , account incomingHost ].
	account incomingSecurity = #none
		ifTrue: [ client := IMAPClient new ]
		ifFalse: [
				client := ZdcSecureIMAPClient new.
				client sniHost: account incomingHost ].
	client openOnHost: addr port: account incomingPort.
	client loginUser: account incomingUser password: account incomingPassword.
	^ client
]
