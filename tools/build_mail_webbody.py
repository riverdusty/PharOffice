#!/usr/bin/env python3
"""Wire PharoWebPresenter into the mail client body pane (renders HTML emails)."""
from genie import G

g = G()
PKG = "PharOffice-Mail-UI"

# swap the bodyText (plain SpText) ivar for a bodyView (PharoWebPresenter)
g.klass("MailClientPresenter", "SpPresenter", PKG,
        ["accountTree", "messageTable", "bodyView", "statusLabel",
         "getMailButton", "composeButton", "replyButton", "deleteButton",
         "accountsButton", "currentFolder", "currentItem", "subscribedAccounts"])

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
		children: [ :node |
			(node isKindOf: MailAccount) ifTrue: [ node folders ]
			ifFalse: [ (node isKindOf: MailFolder) ifTrue: [ node subfolders ] ifFalse: [ #(  ) ] ] ];
		display: [ :node | node displayName ];
		expandRoots.

	messageTable := self newTable.
	messageTable
		addColumn: ((SpStringTableColumn title: 'From' evaluated: [ :i | i displayFrom ]) width: 220; yourself);
		addColumn: (SpStringTableColumn title: 'Subject' evaluated: [ :i | i displaySubject ]);
		addColumn: ((SpStringTableColumn title: 'Date' evaluated: [ :i | self shortDate: i date ]) width: 150; yourself);
		showColumnHeaders.

	bodyView := self instantiate: PharoWebPresenter.

	statusLabel := self newLabel label: 'Ready.'.

	self refreshButtons""")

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
		yourself""")

g.method("MailClientPresenter", """refreshTable
	currentFolder
		ifNil: [ messageTable items: #(  ) ]
		ifNotNil: [ messageTable items: currentFolder items asArray ].
	bodyView renderHtml: ''""")

g.method("MailClientPresenter", """messageSelectionChanged: item
	currentItem := item.
	item ifNil: [ bodyView renderHtml: ''. ^ self refreshButtons ].
	item seen ifFalse: [
		item seen: true.
		accountTree refresh ].
	bodyView renderHtml: (self htmlForItem: item).
	self refreshButtons""")

# build the display HTML: a header block + the message's HTML (or plain-as-html)
g.method("MailClientPresenter", """htmlForItem: item
	^ String streamContents: [ :s |
		s nextPutAll: '<div><b>From:</b> '; nextPutAll: (self htmlEscape: item displayFrom); nextPutAll: '<br>'.
		s nextPutAll: '<b>To:</b> '; nextPutAll: (self htmlEscape: (item toField ifNil: [ '' ])); nextPutAll: '<br>'.
		s nextPutAll: '<b>Subject:</b> '; nextPutAll: (self htmlEscape: item displaySubject); nextPutAll: '<br>'.
		s nextPutAll: '<b>Date:</b> '; nextPutAll: (self htmlEscape: (item date ifNil: [ '' ]) printString); nextPutAll: '</div><hr>'.
		s nextPutAll: item displayBodyHtml ]""")

g.method("MailClientPresenter", """htmlEscape: aString
	^ ((aString ifNil: [ '' ]) asString
		copyReplaceAll: '&' with: '&amp;')
		copyReplaceAll: '<' with: '&lt;'""")

g.report()
