#!/usr/bin/env python3
"""Build PharOffice-Mail-UI: application + main 3-pane client presenter."""
from genie import G

g = G()
PKG = "PharOffice-Mail-UI"

# ------------------------------------------------------------------ Application
g.klass("MailApplication", "SpApplication", PKG, ["store"])
g.method("MailApplication", """store
	^ store ifNil: [ store := MailStore default ]""")
g.method("MailApplication", "store: aStore\n\tstore := aStore")
g.method("MailApplication", """start
	(self newPresenter: MailClientPresenter) open""")
g.method("MailApplication class", """open
	^ self new run""")
g.method("MailApplication", "run\n\tself start")

# -------------------------------------------------------------- Client presenter
g.klass("MailClientPresenter", "SpPresenter", PKG,
        ["accountTree", "messageTable", "bodyText", "statusLabel",
         "getMailButton", "composeButton", "replyButton", "deleteButton",
         "accountsButton", "currentFolder", "currentItem", "subscribedAccounts"])

g.method("MailClientPresenter", "store\n\t^ self application store")

g.method("MailClientPresenter", """initializePresenters
	subscribedAccounts := OrderedCollection new.

	accountsButton := self newButton label: 'Accounts…'; icon: (self iconNamed: #group); yourself.
	getMailButton := self newButton label: 'Get Mail'; icon: (self iconNamed: #refresh); yourself.
	composeButton := self newButton label: 'Compose'; icon: (self iconNamed: #edit); yourself.
	replyButton := self newButton label: 'Reply'; icon: (self iconNamed: #smallForward); yourself.
	deleteButton := self newButton label: 'Delete'; icon: (self iconNamed: #remove); yourself.

	accountTree := self newTree.
	accountTree
		roots: self store accounts;
		children: [ :node | (node isKindOf: MailAccount) ifTrue: [ node folders ] ifFalse: [ #(  ) ] ];
		display: [ :node | node displayName ];
		expandRoots.

	messageTable := self newTable.
	messageTable
		addColumn: ((SpStringTableColumn title: 'From' evaluated: [ :i | i displayFrom ]) width: 220; yourself);
		addColumn: (SpStringTableColumn title: 'Subject' evaluated: [ :i | i displaySubject ]);
		addColumn: ((SpStringTableColumn title: 'Date' evaluated: [ :i | self shortDate: i date ]) width: 150; yourself);
		showColumnHeaders.

	bodyText := self newText.
	bodyText beNotEditable.

	statusLabel := self newLabel label: 'Ready.'.

	self refreshButtons""")

g.method("MailClientPresenter", """shortDate: aDate
	^ aDate ifNil: [ '' ] ifNotNil: [ :d | [ d asDate yyyymmdd ] on: Error do: [ :e | d printString ] ]""")

g.method("MailClientPresenter", """defaultLayout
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
		add: bodyText;
		yourself.
	^ SpBoxLayout newTopToBottom
		add: toolbar expand: false;
		add: (SpPanedLayout newLeftToRight
			positionOfSlider: 0.28;
			add: accountTree;
			add: right;
			yourself);
		add: statusLabel expand: false;
		yourself""")

g.method("MailClientPresenter", """connectPresenters
	accountsButton action: [ self openAccounts ].
	getMailButton action: [ self getMail ].
	composeButton action: [ self compose ].
	replyButton action: [ self reply ].
	deleteButton action: [ self deleteSelected ].
	accountTree whenSelectionChangedDo: [ :sel | self treeSelectionChanged: sel selectedItem ].
	messageTable whenSelectionChangedDo: [ :sel | self messageSelectionChanged: sel selectedItem ].
	self subscribeToAccounts""")

g.method("MailClientPresenter", """initializeWindow: aWindow
	aWindow
		title: 'PharOffice Mail';
		initialExtent: 1000 @ 640.
	aWindow whenClosedDo: [ self unsubscribeAll ]""")

# --- selection helpers
g.method("MailClientPresenter", """currentAccount
	| node |
	node := accountTree selectedItem.
	node isNil ifTrue: [ ^ nil ].
	(node isKindOf: MailAccount) ifTrue: [ ^ node ].
	(node isKindOf: MailFolder) ifTrue: [ ^ node account ].
	^ nil""")

g.method("MailClientPresenter", """treeSelectionChanged: node
	(node isKindOf: MailFolder)
		ifTrue: [ currentFolder := node ]
		ifFalse: [ (node isKindOf: MailAccount) ifTrue: [ currentFolder := node inbox ] ].
	self refreshTable.
	self refreshButtons""")

g.method("MailClientPresenter", """refreshTable
	currentFolder
		ifNil: [ messageTable items: #(  ) ]
		ifNotNil: [ messageTable items: currentFolder items asArray ].
	bodyText text: ''""")

g.method("MailClientPresenter", """messageSelectionChanged: item
	currentItem := item.
	item ifNil: [ bodyText text: ''. ^ self refreshButtons ].
	item seen ifFalse: [
		item seen: true.
		accountTree roots: self store accounts ].
	bodyText text: (self renderItem: item).
	self refreshButtons""")

g.method("MailClientPresenter", """renderItem: item
	^ String streamContents: [ :s |
		s nextPutAll: 'From: '; nextPutAll: item displayFrom; cr.
		s nextPutAll: 'To: '; nextPutAll: (item toField ifNil: [ '' ]); cr.
		s nextPutAll: 'Subject: '; nextPutAll: item displaySubject; cr.
		s nextPutAll: 'Date: '; nextPutAll: (item date ifNil: [ '' ]) printString; cr.
		s cr; nextPutAll: item bodyText ]""")

g.method("MailClientPresenter", """refreshButtons
	| hasItem hasAccount |
	hasItem := currentItem notNil.
	hasAccount := self currentAccount notNil.
	getMailButton enabled: hasAccount.
	replyButton enabled: hasItem.
	deleteButton enabled: hasItem""")

# --- toolbar actions
g.method("MailClientPresenter", """getMail
	self currentAccount ifNotNil: [ :acc |
		self setStatus: 'Fetching…'.
		acc refresh ]""")

g.method("MailClientPresenter", """compose
	| composer |
	composer := self application newPresenter: MailComposePresenter.
	composer client: self.
	composer fromAccount: (self currentAccount ifNil: [ self store accounts ifEmpty: [ nil ] ifNotEmpty: [ :c | c first ] ]).
	composer open""")

g.method("MailClientPresenter", """reply
	currentItem ifNotNil: [ :item |
		| acc composer |
		acc := self currentAccount ifNil: [ self store accounts first ].
		composer := self application newPresenter: MailComposePresenter.
		composer client: self.
		composer fromAccount: acc.
		composer loadReplyTo: item.
		composer open ]""")

g.method("MailClientPresenter", """deleteSelected
	currentItem ifNotNil: [ :item |
		(self confirm: 'Delete this message from the server?') ifTrue: [
			self currentAccount ifNotNil: [ :acc | acc deleteItem: item ].
			currentItem := nil ] ]""")

g.method("MailClientPresenter", """openAccounts
	(self application newPresenter: MailAccountsPresenter)
		client: self;
		openModal.
	self reloadAccounts""")

g.method("MailClientPresenter", """reloadAccounts
	self unsubscribeAll.
	accountTree roots: self store accounts.
	accountTree expandRoots.
	self subscribeToAccounts.
	self refreshButtons""")

# --- status
g.method("MailClientPresenter", """setStatus: aString
	statusLabel label: aString""")

# --- account announcement subscription (marshalled to UI thread)
g.method("MailClientPresenter", """subscribeToAccounts
	self store accounts do: [ :acc |
		acc when: MailFolderChanged send: #onFolderChanged: to: self.
		acc when: MailFoldersChanged send: #onFoldersChanged: to: self.
		acc when: MailAccountStatusChanged send: #onStatusChanged: to: self.
		subscribedAccounts add: acc ]""")

g.method("MailClientPresenter", """unsubscribeAll
	subscribedAccounts do: [ :acc | acc unsubscribe: self ].
	subscribedAccounts := OrderedCollection new""")

g.method("MailClientPresenter", """onFolderChanged: ann
	UIManager default defer: [
		(currentFolder notNil and: [ currentFolder == ann folder ]) ifTrue: [ self refreshTable ].
		accountTree roots: self store accounts ]""")

g.method("MailClientPresenter", """onFoldersChanged: ann
	UIManager default defer: [ accountTree roots: self store accounts. accountTree expandRoots ]""")

g.method("MailClientPresenter", """onStatusChanged: ann
	UIManager default defer: [ self setStatus: ann status ]""")

g.report()
