Class {
	#name : 'MailClientPresenter',
	#superclass : 'SpPresenter',
	#instVars : [
		'accountTree',
		'messageTable',
		'bodyView',
		'statusLabel',
		'getMailButton',
		'composeButton',
		'replyButton',
		'deleteButton',
		'accountsButton',
		'currentFolder',
		'currentItem',
		'subscribedAccounts'
	],
	#category : 'PharOffice-Mail-UI',
	#package : 'PharOffice-Mail-UI'
}

{ #category : 'as yet unclassified' }
MailClientPresenter >> autoFetchCurrentFolder [

	(currentFolder notNil and: [ currentFolder account notNil ]) ifTrue: [ currentFolder account fetchFolder: currentFolder ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> compose [

	| composer |
	composer := self application newPresenter: MailComposePresenter.
	composer client: self.
	composer fromAccount: (self currentAccount ifNil: [ self store accounts ifEmpty: [ nil ] ifNotEmpty: [ :c | c first ] ]).
	composer open
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> connectPresenters [

	accountsButton action: [ self openAccounts ].
	getMailButton action: [ self getMail ].
	composeButton action: [ self compose ].
	replyButton action: [ self reply ].
	deleteButton action: [ self deleteSelected ].
	accountTree whenSelectionChangedDo: [ :sel | self treeSelectionChanged: sel selectedItem ].
	messageTable whenSelectionChangedDo: [ :sel | self messageSelectionChanged: sel selectedItem ].
	self subscribeToAccounts
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> currentAccount [

	| node |
	node := accountTree selectedItem.
	node isNil ifTrue: [ ^ nil ].
	(node isKindOf: MailAccount) ifTrue: [ ^ node ].
	(node isKindOf: MailFolder) ifTrue: [ ^ node account ].
	^ nil
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> defaultLayout [

	| toolbar right |
	toolbar := SpBoxLayout newLeftToRight
		           spacing: 4;
		           add: accountsButton expand: false;
		           add: getMailButton expand: false;
		           add: composeButton expand: false;
		           add: replyButton expand: false;
		           add: deleteButton expand: false;
		           yourself.
	right := SpPanedLayout newTopToBottom
		         positionOfSlider: 0.4;
		         add: messageTable;
		         add: bodyView;
		         yourself.
	^ SpBoxLayout newTopToBottom
		  add: toolbar expand: false;
		  add: (SpPanedLayout newLeftToRight
				   positionOfSlider: 0.28;
				   add: accountTree;
				   add: right;
				   yourself);
		  add: statusLabel expand: false;
		  yourself
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> deleteSelected [

	currentItem ifNotNil: [ :item |
			(self confirm: 'Delete this message from the server?') ifTrue: [
					self currentAccount ifNotNil: [ :acc | acc deleteItem: item ].
					currentItem := nil ] ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> getMail [

	| acc |
	acc := self currentAccount.
	acc ifNil: [ ^ self ].
	acc incomingProtocol = #imap ifTrue: [ acc refreshFolders ].
	self setStatus: 'Fetching…'.
	currentFolder ifNotNil: [ :f | acc fetchFolder: f ] ifNil: [ acc refresh ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> htmlEscape: aString [

	^ ((aString ifNil: [ '' ]) asString copyReplaceAll: '&' with: '&amp;') copyReplaceAll: '<' with: '&lt;'
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> htmlForItem: item [

	^ String streamContents: [ :s |
			  s
				  nextPutAll: '<div><b>From:</b> ';
				  nextPutAll: (self htmlEscape: item displayFrom);
				  nextPutAll: '<br>'.
			  s
				  nextPutAll: '<b>To:</b> ';
				  nextPutAll: (self htmlEscape: (item toField ifNil: [ '' ]));
				  nextPutAll: '<br>'.
			  s
				  nextPutAll: '<b>Subject:</b> ';
				  nextPutAll: (self htmlEscape: item displaySubject);
				  nextPutAll: '<br>'.
			  s
				  nextPutAll: '<b>Date:</b> ';
				  nextPutAll: (self htmlEscape: (item date ifNil: [ '' ]) printString);
				  nextPutAll: '</div><hr>'.
			  s nextPutAll: item displayBodyHtml ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> initializePresenters [

	subscribedAccounts := OrderedCollection new.

	accountsButton := self newButton
		                  label: 'Accounts…';
		                  icon: (self iconNamed: #group);
		                  yourself.
	getMailButton := self newButton
		                 label: 'Get Mail';
		                 icon: (self iconNamed: #refresh);
		                 yourself.
	composeButton := self newButton
		                 label: 'Compose';
		                 icon: (self iconNamed: #edit);
		                 yourself.
	replyButton := self newButton
		               label: 'Reply';
		               icon: (self iconNamed: #smallForward);
		               yourself.
	deleteButton := self newButton
		                label: 'Delete';
		                icon: (self iconNamed: #remove);
		                yourself.

	accountTree := self newTree.
	accountTree
		roots: self store accounts;
		children: [ :node |
				(node isKindOf: MailAccount)
					ifTrue: [ node folders ]
					ifFalse: [
							(node isKindOf: MailFolder)
								ifTrue: [ node subfolders ]
								ifFalse: [ #(  ) ] ] ];
		display: [ :node | node displayName ];
		expandRoots.

	messageTable := self newTable.
	messageTable
		addColumn: ((SpStringTableColumn title: 'From' evaluated: [ :i | i displayFrom ])
				 width: 220;
				 yourself);
		addColumn: (SpStringTableColumn title: 'Subject' evaluated: [ :i | i displaySubject ]);
		addColumn: ((SpStringTableColumn title: 'Date' evaluated: [ :i | self shortDate: i date ])
				 width: 150;
				 yourself);
		showColumnHeaders.

	bodyView := self instantiate: PharoWebPresenter.

	statusLabel := self newLabel label: 'Ready.'.

	self refreshButtons
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> initializeWindow: aWindow [

	aWindow
		title: 'PharOffice Mail';
		initialExtent: 1000 @ 640.
	aWindow whenClosedDo: [ self unsubscribeAll ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> messageSelectionChanged: item [

	currentItem := item.
	item ifNil: [
			bodyView renderHtml: ''.
			^ self refreshButtons ].
	item seen ifFalse: [
			item seen: true.
			accountTree refresh ].
	bodyView renderHtml: (self htmlForItem: item) inlineImages: [ item inlineImageForms ].
	self refreshButtons
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> onFolderChanged: ann [

	UIManager default defer: [
			(currentFolder notNil and: [ currentFolder == ann folder ]) ifTrue: [ self refreshTable ].
			accountTree refresh ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> onFoldersChanged: ann [

	UIManager default defer: [
			accountTree roots: self store accounts.
			accountTree expandAll ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> onStatusChanged: ann [

	UIManager default defer: [ self setStatus: ann status ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> openAccounts [

	(self application instantiate: MailAccountsPresenter)
		client: self;
		openModal.
	self reloadAccounts
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> refreshButtons [

	| hasItem hasAccount |
	hasItem := currentItem notNil.
	hasAccount := self currentAccount notNil.
	getMailButton enabled: hasAccount.
	replyButton enabled: hasItem.
	deleteButton enabled: hasItem
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> refreshTable [

	currentFolder ifNil: [ messageTable items: #(  ) ] ifNotNil: [ messageTable items: currentFolder items asArray ].
	bodyView renderHtml: ''
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> reloadAccounts [

	self unsubscribeAll.
	accountTree roots: self store accounts.
	accountTree expandRoots.
	self subscribeToAccounts.
	self refreshButtons
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> renderItem: item [

	^ String streamContents: [ :s |
			  s
				  nextPutAll: 'From: ';
				  nextPutAll: item displayFrom;
				  cr.
			  s
				  nextPutAll: 'To: ';
				  nextPutAll: (item toField ifNil: [ '' ]);
				  cr.
			  s
				  nextPutAll: 'Subject: ';
				  nextPutAll: item displaySubject;
				  cr.
			  s
				  nextPutAll: 'Date: ';
				  nextPutAll: (item date ifNil: [ '' ]) printString;
				  cr.
			  s
				  cr;
				  nextPutAll: item bodyText ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> reply [

	currentItem ifNotNil: [ :item |
			| acc composer |
			acc := self currentAccount ifNil: [ self store accounts first ].
			composer := self application newPresenter: MailComposePresenter.
			composer client: self.
			composer fromAccount: acc.
			composer loadReplyTo: item.
			composer open ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> setStatus: aString [

	statusLabel label: aString
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> shortDate: aDate [

	^ aDate ifNil: [ '' ] ifNotNil: [ :d |
			  [ d asDate yyyymmdd ]
				  on: Error
				  do: [ :e | d printString ] ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> store [

	^ self application store
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> subscribeToAccounts [

	self store accounts do: [ :acc |
			acc when: MailFolderChanged send: #onFolderChanged: to: self.
			acc when: MailFoldersChanged send: #onFoldersChanged: to: self.
			acc when: MailAccountStatusChanged send: #onStatusChanged: to: self.
			subscribedAccounts add: acc ]
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> treeSelectionChanged: node [

	node isNil ifTrue: [ ^ self ].
	(node isKindOf: MailFolder)
		ifTrue: [ currentFolder := node ]
		ifFalse: [ (node isKindOf: MailAccount) ifTrue: [ currentFolder := node inbox ] ].
	self refreshTable.
	self refreshButtons.
	self autoFetchCurrentFolder
]

{ #category : 'as yet unclassified' }
MailClientPresenter >> unsubscribeAll [

	subscribedAccounts do: [ :acc | acc unsubscribe: self ].
	subscribedAccounts := OrderedCollection new
]
