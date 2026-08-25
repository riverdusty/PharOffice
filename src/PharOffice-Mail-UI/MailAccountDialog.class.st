Class {
	#name : 'MailAccountDialog',
	#superclass : 'SpPresenter',
	#instVars : [
		'account',
		'isOk',
		'nameInput',
		'emailInput',
		'realNameInput',
		'inProtocolDrop',
		'inHostInput',
		'inPortInput',
		'inSecurityDrop',
		'inUserInput',
		'inPasswordInput',
		'outHostInput',
		'outPortInput',
		'outSecurityDrop',
		'outUserInput',
		'outPasswordInput'
	],
	#category : 'PharOffice-Mail-UI',
	#package : 'PharOffice-Mail-UI'
}

{ #category : 'as yet unclassified' }
MailAccountDialog >> accept [

	account name: nameInput text trimBoth.
	account email: emailInput text trimBoth.
	account realName: realNameInput text trimBoth.
	account incomingProtocol: inProtocolDrop selectedItem.
	account incomingHost: inHostInput text trimBoth.
	account incomingPort: (self intFrom: inPortInput text).
	account incomingSecurity: inSecurityDrop selectedItem.
	account incomingUser: inUserInput text trimBoth.
	account incomingPassword: inPasswordInput text.
	account outgoingHost: outHostInput text trimBoth.
	account outgoingPort: (self intFrom: outPortInput text).
	account outgoingSecurity: outSecurityDrop selectedItem.
	account outgoingUser: outUserInput text trimBoth.
	account outgoingPassword: outPasswordInput text
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> account [

	^ account
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> account: anAccount [

	account := anAccount.
	self fillFromAccount
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> applyProtocolDefaults: aProtocol [

	inPortInput text isEmpty ifFalse: [ ^ self ].
	aProtocol = #imap
		ifTrue: [ inPortInput text: '993' ]
		ifFalse: [ inPortInput text: '995' ]
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> defaultLayout [

	| grid |
	grid := SpGridLayout new
		        beColumnNotHomogeneous;
		        column: 2 expand: true;
		        columnSpacing: 6;
		        rowSpacing: 4;
		        add: (self lbl: 'Account name:') atPoint: 1 @ 1;
		        add: nameInput atPoint: 2 @ 1;
		        add: (self lbl: 'Email address:') atPoint: 1 @ 2;
		        add: emailInput atPoint: 2 @ 2;
		        add: (self lbl: 'Your name:') atPoint: 1 @ 3;
		        add: realNameInput atPoint: 2 @ 3;
		        add: (self sectionLabel: 'Incoming mail') atPoint: 1 @ 4 span: 2 @ 1;
		        add: (self lbl: 'Protocol:') at: 1 @ 5;
		        add: inProtocolDrop at: 2 @ 5;
		        add: (self lbl: 'Server:') at: 1 @ 6;
		        add: inHostInput at: 2 @ 6;
		        add: (self lbl: 'Port:') at: 1 @ 7;
		        add: inPortInput at: 2 @ 7;
		        add: (self lbl: 'Security:') at: 1 @ 8;
		        add: inSecurityDrop at: 2 @ 8;
		        add: (self lbl: 'Username:') at: 1 @ 9;
		        add: inUserInput at: 2 @ 9;
		        add: (self lbl: 'Password:') at: 1 @ 10;
		        add: inPasswordInput at: 2 @ 10;
		        add: (self sectionLabel: 'Outgoing mail (SMTP)') at: 1 @ 11 span: 2 @ 1;
		        add: (self lbl: 'Server:') at: 1 @ 12;
		        add: outHostInput at: 2 @ 12;
		        add: (self lbl: 'Port:') at: 1 @ 13;
		        add: outPortInput at: 2 @ 13;
		        add: (self lbl: 'Security:') at: 1 @ 14;
		        add: outSecurityDrop at: 2 @ 14;
		        add: (self lbl: 'Username:') at: 1 @ 15;
		        add: outUserInput at: 2 @ 15;
		        add: (self lbl: 'Password:') at: 1 @ 16;
		        add: outPasswordInput at: 2 @ 16;
		        yourself.
	^ grid
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> fillFromAccount [

	account ifNil: [ ^ self ].
	nameInput ifNil: [ ^ self ].
	nameInput text: (account name ifNil: [ '' ]).
	emailInput text: (account email ifNil: [ '' ]).
	realNameInput text: (account realName ifNil: [ '' ]).
	inProtocolDrop selectItem: (account incomingProtocol ifNil: [ #pop3 ]).
	inHostInput text: (account incomingHost ifNil: [ '' ]).
	inPortInput text: (account incomingPort ifNil: [ '' ]) printString.
	inSecurityDrop selectItem: (account incomingSecurity ifNil: [ #ssl ]).
	inUserInput text: (account incomingUser ifNil: [ '' ]).
	inPasswordInput text: (account incomingPassword ifNil: [ '' ]).
	outHostInput text: (account outgoingHost ifNil: [ '' ]).
	outPortInput text: (account outgoingPort ifNil: [ '' ]) printString.
	outSecurityDrop selectItem: (account outgoingSecurity ifNil: [ #starttls ]).
	outUserInput text: (account outgoingUser ifNil: [ '' ]).
	outPasswordInput text: (account outgoingPassword ifNil: [ '' ])
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> initializeDialogWindow: aDialog [

	aDialog
		title: 'Mail Account';
		initialExtent: 460 @ 560;
		addButton: 'Save' do: [ :d |
				self accept.
				isOk := true.
				d close ];
		addButton: 'Cancel' do: [ :d |
				isOk := false.
				d close ]
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> initializePresenters [

	nameInput := self newTextInput.
	emailInput := self newTextInput.
	realNameInput := self newTextInput.
	inProtocolDrop := self newDropList.
	inProtocolDrop
		items: #( #pop3 #imap );
		display: [ :s | s asUppercase ].
	inHostInput := self newTextInput.
	inPortInput := self newTextInput.
	inSecurityDrop := self newDropList.
	inSecurityDrop
		items: #( #ssl #starttls #none );
		display: [ :s | self securityLabel: s ].
	inUserInput := self newTextInput.
	inPasswordInput := self newTextInput
		                   bePassword;
		                   yourself.
	outHostInput := self newTextInput.
	outPortInput := self newTextInput.
	outSecurityDrop := self newDropList.
	outSecurityDrop
		items: #( #ssl #starttls #none );
		display: [ :s | self securityLabel: s ].
	outUserInput := self newTextInput.
	outPasswordInput := self newTextInput
		                    bePassword;
		                    yourself.
	inProtocolDrop whenSelectedItemChangedDo: [ :p | self applyProtocolDefaults: p ]
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> intFrom: aString [

	^ aString trimBoth isEmpty
		  ifTrue: [ nil ]
		  ifFalse: [ aString asInteger ]
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> lbl: aString [

	^ self newLabel label: aString
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> openModalIsOk [

	isOk := false.
	self openModal.
	^ isOk
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> sectionLabel: aString [

	^ self newLabel label: aString
]

{ #category : 'as yet unclassified' }
MailAccountDialog >> securityLabel: aSymbol [

	aSymbol = #ssl ifTrue: [ ^ 'SSL / TLS' ].
	aSymbol = #starttls ifTrue: [ ^ 'STARTTLS' ].
	^ 'None (plain)'
]
