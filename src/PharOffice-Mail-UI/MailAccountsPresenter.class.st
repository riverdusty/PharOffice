Class {
	#name : 'MailAccountsPresenter',
	#superclass : 'SpPresenter',
	#instVars : [
		'client',
		'accountList',
		'addButton',
		'editButton',
		'removeButton'
	],
	#category : 'PharOffice-Mail-UI',
	#package : 'PharOffice-Mail-UI'
}

{ #category : 'as yet unclassified' }
MailAccountsPresenter >> addAccount [

	| account dialog |
	account := MailAccount new.
	dialog := self application instantiate: MailAccountDialog.
	dialog account: account.
	dialog openModalIsOk ifTrue: [
			self store addAccount: account.
			self refresh ]
]

{ #category : 'as yet unclassified' }
MailAccountsPresenter >> client [

	^ client
]

{ #category : 'as yet unclassified' }
MailAccountsPresenter >> client: aClient [

	client := aClient
]

{ #category : 'as yet unclassified' }
MailAccountsPresenter >> connectPresenters [

	addButton action: [ self addAccount ].
	editButton action: [ self editAccount ].
	removeButton action: [ self removeAccount ]
]

{ #category : 'as yet unclassified' }
MailAccountsPresenter >> defaultLayout [

	^ SpBoxLayout newTopToBottom
		  add: accountList;
		  add: (SpBoxLayout newLeftToRight
				   spacing: 4;
				   add: addButton expand: false;
				   add: editButton expand: false;
				   add: removeButton expand: false;
				   yourself)
		  expand: false;
		  yourself
]

{ #category : 'as yet unclassified' }
MailAccountsPresenter >> editAccount [

	accountList selectedItem ifNotNil: [ :account |
			| dialog |
			dialog := self application instantiate: MailAccountDialog.
			dialog account: account.
			dialog openModalIsOk ifTrue: [
					self store save.
					self refresh ] ]
]

{ #category : 'as yet unclassified' }
MailAccountsPresenter >> initializePresenters [

	accountList := self newList.
	accountList
		items: self store accounts;
		display: [ :a | a displayName , '  —  ' , (a email ifNil: [ '' ]) ].
	addButton := self newButton
		             label: 'Add…';
		             icon: (self iconNamed: #add);
		             yourself.
	editButton := self newButton
		              label: 'Edit…';
		              icon: (self iconNamed: #edit);
		              yourself.
	removeButton := self newButton
		                label: 'Remove';
		                icon: (self iconNamed: #remove);
		                yourself
]

{ #category : 'as yet unclassified' }
MailAccountsPresenter >> initializeWindow: aWindow [

	aWindow
		title: 'Mail Accounts';
		initialExtent: 460 @ 320
]

{ #category : 'as yet unclassified' }
MailAccountsPresenter >> refresh [

	accountList items: self store accounts
]

{ #category : 'as yet unclassified' }
MailAccountsPresenter >> removeAccount [

	accountList selectedItem ifNotNil: [ :account |
			(self application newConfirm
				 message: 'Remove account ' , account displayName , '?';
				 openModal) ifTrue: [
					self store removeAccount: account.
					self refresh ] ]
]

{ #category : 'as yet unclassified' }
MailAccountsPresenter >> store [

	^ self application store
]
