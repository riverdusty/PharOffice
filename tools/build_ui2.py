#!/usr/bin/env python3
"""Compose window + account manager + account dialog."""
from genie import G

g = G()
PKG = "PharOffice-Mail-UI"

# =============================================================== ComposePresenter
g.method("MailComposePresenter", "client\n\t^ client")
g.method("MailComposePresenter", "client: aClient\n\tclient := aClient")
# add remaining slots via class redefinition
g.klass("MailComposePresenter", "SpPresenter", PKG,
        ["client", "fromAccount", "accountDrop", "toInput", "ccInput",
         "subjectInput", "bodyText", "sendButton", "cancelButton", "statusLabel"])
g.method("MailComposePresenter", "store\n\t^ self application store")
g.method("MailComposePresenter", """initializePresenters
	accountDrop := self newDropList.
	accountDrop items: self store accounts; display: [ :a | a displayName ].
	toInput := self newTextInput placeholder: 'recipient@example.com, …'; yourself.
	ccInput := self newTextInput placeholder: '(optional)'; yourself.
	subjectInput := self newTextInput placeholder: 'Subject'; yourself.
	bodyText := self newText.
	sendButton := self newButton label: 'Send'; icon: (self iconNamed: #smallForward); yourself.
	cancelButton := self newButton label: 'Cancel'; yourself.
	statusLabel := self newLabel label: ''""")
g.method("MailComposePresenter", """fieldRow: aString input: aPresenter
	| row |
	row := SpBoxLayout newLeftToRight.
	row spacing: 6.
	row add: (self newLabel label: aString) withConstraints: [ :c | c width: 70 ].
	row add: aPresenter.
	^ row""")
g.method("MailComposePresenter", """defaultLayout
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
			yourself) expand: false;
		yourself""")
g.method("MailComposePresenter", """connectPresenters
	sendButton action: [ self doSend ].
	cancelButton action: [ self close ]""")
g.method("MailComposePresenter", """initializeWindow: aWindow
	aWindow title: 'Compose Message'; initialExtent: 640 @ 480""")
g.method("MailComposePresenter", """fromAccount: anAccount
	fromAccount := anAccount.
	anAccount ifNotNil: [ accountDrop selectItem: anAccount ]""")
g.method("MailComposePresenter", """selectedAccount
	^ accountDrop selectedItem ifNil: [ fromAccount ]""")
g.method("MailComposePresenter", """loadReplyTo: aMailItem
	| composer |
	composer := MailComposer replyTo: aMailItem from: (self selectedAccount ifNotNil: [ :a | a email ]).
	toInput text: composer toField.
	subjectInput text: composer subjectField.
	bodyText text: composer bodyText""")
g.method("MailComposePresenter", """close
	self window ifNotNil: [ :w | w close ]""")
g.method("MailComposePresenter", """doSend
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
	account
		sendMessage: msg
		onSuccess: [ self close ]
		onError: [ :e | sendButton enabled: true. self alert: 'Send failed: ' , e messageText ]""")
g.method("MailComposePresenter", """alert: aString
	(self application) ifNotNil: [ :app | app newInform label: aString; openModal ]""")

# ============================================================== AccountsPresenter
g.klass("MailAccountsPresenter", "SpPresenter", PKG,
        ["client", "accountList", "addButton", "editButton", "removeButton"])
g.method("MailAccountsPresenter", "client\n\t^ client")
g.method("MailAccountsPresenter", "client: aClient\n\tclient := aClient")
g.method("MailAccountsPresenter", "store\n\t^ self application store")
g.method("MailAccountsPresenter", """initializePresenters
	accountList := self newList.
	accountList items: self store accounts; display: [ :a | a displayName , '  —  ' , (a email ifNil: [ '' ]) ].
	addButton := self newButton label: 'Add…'; icon: (self iconNamed: #add); yourself.
	editButton := self newButton label: 'Edit…'; icon: (self iconNamed: #edit); yourself.
	removeButton := self newButton label: 'Remove'; icon: (self iconNamed: #remove); yourself""")
g.method("MailAccountsPresenter", """defaultLayout
	^ SpBoxLayout newTopToBottom
		add: accountList;
		add: (SpBoxLayout newLeftToRight
			spacing: 4;
			add: addButton expand: false;
			add: editButton expand: false;
			add: removeButton expand: false;
			yourself) expand: false;
		yourself""")
g.method("MailAccountsPresenter", """connectPresenters
	addButton action: [ self addAccount ].
	editButton action: [ self editAccount ].
	removeButton action: [ self removeAccount ]""")
g.method("MailAccountsPresenter", """initializeWindow: aWindow
	aWindow title: 'Mail Accounts'; initialExtent: 460 @ 320""")
g.method("MailAccountsPresenter", """refresh
	accountList items: self store accounts""")
g.method("MailAccountsPresenter", """addAccount
	| account dialog |
	account := MailAccount new.
	dialog := self application newPresenter: MailAccountDialog.
	dialog account: account.
	(dialog openModalIsOk) ifTrue: [ self store addAccount: account. self refresh ]""")
g.method("MailAccountsPresenter", """editAccount
	accountList selectedItem ifNotNil: [ :account |
		| dialog |
		dialog := self application newPresenter: MailAccountDialog.
		dialog account: account.
		(dialog openModalIsOk) ifTrue: [ self store save. self refresh ] ]""")
g.method("MailAccountsPresenter", """removeAccount
	accountList selectedItem ifNotNil: [ :account |
		(self application newConfirm label: 'Remove account ' , account displayName , '?'; openModal)
			ifTrue: [ self store removeAccount: account. self refresh ] ]""")

g.report()
