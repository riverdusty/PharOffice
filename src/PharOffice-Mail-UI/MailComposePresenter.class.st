Class {
	#name : 'MailComposePresenter',
	#superclass : 'SpPresenter',
	#instVars : [
		'client',
		'fromAccount',
		'accountDrop',
		'toInput',
		'ccInput',
		'subjectInput',
		'bodyText',
		'sendButton',
		'cancelButton',
		'statusLabel'
	],
	#category : 'PharOffice-Mail-UI',
	#package : 'PharOffice-Mail-UI'
}

{ #category : 'as yet unclassified' }
MailComposePresenter >> alert: aString [

	self application ifNotNil: [ :app |
			app newInform
				label: aString;
				openModal ]
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> client [

	^ client
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> client: aClient [

	client := aClient
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> close [

	self window ifNotNil: [ :w | w close ]
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> connectPresenters [

	sendButton action: [ self doSend ].
	cancelButton action: [ self close ]
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> defaultLayout [

	^ SpBoxLayout newTopToBottom
		  spacing: 4;
		  add: (self fieldRow: 'From:' input: accountDrop) expand: false;
		  add: (self fieldRow: 'To:' input: toInput) expand: false;
		  add: (self fieldRow: 'Cc:' input: ccInput) expand: false;
		  add: (self fieldRow: 'Subject:' input: subjectInput) expand: false;
		  add: bodyText;
		  add: (SpBoxLayout newLeftToRight
				   spacing: 6;
				   add: statusLabel;
				   addLast: cancelButton expand: false;
				   addLast: sendButton expand: false;
				   yourself)
		  expand: false;
		  yourself
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> doSend [

	| account composer msg |
	account := self selectedAccount.
	account ifNil: [ ^ self alert: 'Choose an account to send from.' ].
	toInput text trimBoth isEmpty ifTrue: [ ^ self alert: 'Enter at least one recipient.' ].
	composer := MailComposer new.
	composer fromAddress: account email.
	composer toField: toInput text.
	composer ccField: ccInput text.
	composer subjectField: subjectInput text.
	composer bodyText: bodyText text.
	msg := composer message.
	statusLabel label: 'Sending…'.
	sendButton enabled: false.
	account sendMessage: msg onSuccess: [ self close ] onError: [ :e |
			sendButton enabled: true.
			self alert: 'Send failed: ' , e messageText ]
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> fieldRow: aString input: aPresenter [

	| row |
	row := SpBoxLayout newLeftToRight.
	row spacing: 6.
	row add: (self newLabel label: aString) withConstraints: [ :c | c width: 70 ].
	row add: aPresenter.
	^ row
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> fromAccount: anAccount [

	fromAccount := anAccount.
	anAccount ifNotNil: [ accountDrop selectItem: anAccount ]
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> initializePresenters [

	accountDrop := self newDropList.
	accountDrop
		items: self store accounts;
		display: [ :a | a displayName ].
	toInput := self newTextInput
		           placeholder: 'recipient@example.com, …';
		           yourself.
	ccInput := self newTextInput
		           placeholder: '(optional)';
		           yourself.
	subjectInput := self newTextInput
		                placeholder: 'Subject';
		                yourself.
	bodyText := self newText.
	sendButton := self newButton
		              label: 'Send';
		              icon: (self iconNamed: #smallForward);
		              yourself.
	cancelButton := self newButton
		                label: 'Cancel';
		                yourself.
	statusLabel := self newLabel label: ''
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> initializeWindow: aWindow [

	aWindow
		title: 'Compose Message';
		initialExtent: 640 @ 480
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> loadReplyTo: aMailItem [

	| composer |
	composer := MailComposer replyTo: aMailItem from: (self selectedAccount ifNotNil: [ :a | a email ]).
	toInput text: composer toField.
	subjectInput text: composer subjectField.
	bodyText text: composer bodyText
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> selectedAccount [

	^ accountDrop selectedItem ifNil: [ fromAccount ]
]

{ #category : 'as yet unclassified' }
MailComposePresenter >> store [

	^ self application store
]
