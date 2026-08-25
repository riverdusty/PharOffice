Class {
	#name : 'MailAccount',
	#superclass : 'Object',
	#instVars : [
		'name',
		'email',
		'realName',
		'incomingProtocol',
		'incomingHost',
		'incomingPort',
		'incomingSecurity',
		'incomingUser',
		'incomingPassword',
		'outgoingHost',
		'outgoingPort',
		'outgoingSecurity',
		'outgoingUser',
		'outgoingPassword',
		'folders',
		'announcer'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
MailAccount class >> fromStonDictionary: aDict [

	| a |
	a := self new.
	aDict at: #name ifPresent: [ :v | a name: v ].
	aDict at: #email ifPresent: [ :v | a email: v ].
	aDict at: #realName ifPresent: [ :v | a realName: v ].
	aDict at: #incomingProtocol ifPresent: [ :v | a incomingProtocol: v asSymbol ].
	aDict at: #incomingHost ifPresent: [ :v | a incomingHost: v ].
	aDict at: #incomingPort ifPresent: [ :v | a incomingPort: v ].
	aDict at: #incomingSecurity ifPresent: [ :v | a incomingSecurity: v asSymbol ].
	aDict at: #incomingUser ifPresent: [ :v | a incomingUser: v ].
	aDict at: #incomingPassword ifPresent: [ :v | a incomingPassword: v ].
	aDict at: #outgoingHost ifPresent: [ :v | a outgoingHost: v ].
	aDict at: #outgoingPort ifPresent: [ :v | a outgoingPort: v ].
	aDict at: #outgoingSecurity ifPresent: [ :v | a outgoingSecurity: v asSymbol ].
	aDict at: #outgoingUser ifPresent: [ :v | a outgoingUser: v ].
	aDict at: #outgoingPassword ifPresent: [ :v | a outgoingPassword: v ].
	^ a
]

{ #category : 'as yet unclassified' }
MailAccount class >> soilTransientInstVars [
	"announcer and folders are runtime state, not persisted."

	^ #( announcer folders )
]

{ #category : 'as yet unclassified' }
MailAccount >> allFolders [
	"All folders, flattened depth-first (top-level + nested)."

	| all |
	all := OrderedCollection new.
	folders do: [ :f | f allFoldersDo: [ :each | all add: each ] ].
	^ all
]

{ #category : 'as yet unclassified' }
MailAccount >> announce: anAnnouncement [

	self announcer announce: anAnnouncement
]

{ #category : 'as yet unclassified' }
MailAccount >> announceStatus: aString busy: aBoolean [

	self announce: (MailAccountStatusChanged account: self status: aString busy: aBoolean)
]

{ #category : 'as yet unclassified' }
MailAccount >> announcer [

	^ announcer ifNil: [ announcer := Announcer new ]
]

{ #category : 'as yet unclassified' }
MailAccount >> asStonDictionary [

	^ OrderedDictionary new
		  at: #name put: name;
		  at: #email put: email;
		  at: #realName put: realName;
		  at: #incomingProtocol put: incomingProtocol;
		  at: #incomingHost put: incomingHost;
		  at: #incomingPort put: incomingPort;
		  at: #incomingSecurity put: incomingSecurity;
		  at: #incomingUser put: incomingUser;
		  at: #incomingPassword put: incomingPassword;
		  at: #outgoingHost put: outgoingHost;
		  at: #outgoingPort put: outgoingPort;
		  at: #outgoingSecurity put: outgoingSecurity;
		  at: #outgoingUser put: outgoingUser;
		  at: #outgoingPassword put: outgoingPassword;
		  yourself
]

{ #category : 'as yet unclassified' }
MailAccount >> backend [

	incomingProtocol = #imap ifTrue: [ ^ ImapBackend on: self ].
	^ Pop3Backend on: self
]

{ #category : 'as yet unclassified' }
MailAccount >> deleteItem: aMailItem [

	[
		[
			self backend deleteItem: aMailItem.
			aMailItem folder removeItem: aMailItem.
			self announce: (MailFolderChanged account: self folder: aMailItem folder) ]
			on: Error
			do: [ :e | self announceStatus: 'Delete failed — ' , (self describeError: e) busy: false ] ]
		forkAt: Processor userBackgroundPriority
		named: 'mail delete'
]

{ #category : 'as yet unclassified' }
MailAccount >> describeError: anError [

	| msg |
	msg := [ anError messageText ]
		       on: Error
		       do: [ :e | nil ].
	(msg isNil or: [ msg isEmpty ])
		ifTrue: [ ^ anError class name ]
		ifFalse: [ ^ anError class name , ': ' , msg ]
]

{ #category : 'as yet unclassified' }
MailAccount >> diagnoseImap [

	^ (ImapBackend on: self) diagnose
]

{ #category : 'as yet unclassified' }
MailAccount >> diagnoseIncoming [

	^ self backend diagnose
]

{ #category : 'as yet unclassified' }
MailAccount >> displayName [

	^ (name isNil or: [ name isEmpty ])
		  ifTrue: [ email ifNil: [ '(new account)' ] ]
		  ifFalse: [ name ]
]

{ #category : 'as yet unclassified' }
MailAccount >> email [

	^ email
]

{ #category : 'as yet unclassified' }
MailAccount >> email: anObject [

	email := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> ensureFolderAtPath: aPath label: aLabel parent: parentFolder [

	^ (self folderAtPath: aPath) ifNil: [
			  | folder |
			  folder := MailFolder named: aPath account: self.
			  folder label: aLabel.
			  parentFolder ifNil: [ folders addLast: folder ] ifNotNil: [ parentFolder addSubfolder: folder ].
			  folder ]
]

{ #category : 'as yet unclassified' }
MailAccount >> ensureFolderNamed: aString [

	^ (self folderAtPath: aString) ifNil: [
			  | f |
			  f := MailFolder named: aString account: self.
			  f label: aString.
			  folders addLast: f.
			  self announce: (MailFoldersChanged account: self).
			  f ]
]

{ #category : 'as yet unclassified' }
MailAccount >> ensureFolderTreeFor: aMailbox [

	| comps delim pathSoFar parentFolder |
	comps := aMailbox pathComponents.
	delim := (aMailbox delimiter isNil or: [ aMailbox delimiter isEmpty ])
		         ifTrue: [ '/' ]
		         ifFalse: [ aMailbox delimiter ].
	parentFolder := nil.
	pathSoFar := ''.
	comps doWithIndex: [ :comp :i |
			pathSoFar := i = 1
				             ifTrue: [ comp ]
				             ifFalse: [ pathSoFar , delim , comp ].
			parentFolder := self ensureFolderAtPath: pathSoFar label: comp parent: parentFolder ].
	^ parentFolder
]

{ #category : 'as yet unclassified' }
MailAccount >> fetchFolder: aFolder [

	[
		[
			self announceStatus: 'Fetching ' , aFolder label , '…' busy: true.
			self backend fetchInto: aFolder.
			aFolder loaded: true.
			self announce: (MailFolderChanged account: self folder: aFolder).
			self announceStatus: 'Idle' busy: false ]
			on: Error
			do: [ :e | self announceStatus: 'Error — ' , (self describeError: e) busy: false ] ]
		forkAt: Processor userBackgroundPriority
		named: 'mail fetch ' , self displayName
]

{ #category : 'as yet unclassified' }
MailAccount >> folderAtPath: aPath [

	^ self allFolders detect: [ :f | f name = aPath ] ifNone: [ nil ]
]

{ #category : 'as yet unclassified' }
MailAccount >> folderNamed: aString [

	^ folders detect: [ :f | f name = aString ] ifNone: [ nil ]
]

{ #category : 'as yet unclassified' }
MailAccount >> folders [

	^ folders ifNil: [ folders := OrderedCollection new ]
]

{ #category : 'as yet unclassified' }
MailAccount >> inbox [

	^ self ensureFolderNamed: 'INBOX'
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingHost [

	^ incomingHost
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingHost: anObject [

	incomingHost := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingPassword [

	^ incomingPassword
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingPassword: anObject [

	incomingPassword := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingPort [

	^ incomingPort
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingPort: anObject [

	incomingPort := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingProtocol [

	^ incomingProtocol
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingProtocol: anObject [

	incomingProtocol := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingSecurity [

	^ incomingSecurity
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingSecurity: anObject [

	incomingSecurity := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingUser [

	^ incomingUser
]

{ #category : 'as yet unclassified' }
MailAccount >> incomingUser: anObject [

	incomingUser := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> initialize [

	super initialize.
	folders := OrderedCollection new.
	incomingProtocol := #pop3.
	incomingSecurity := #ssl.
	outgoingSecurity := #starttls.
	realName := ''
]

{ #category : 'as yet unclassified' }
MailAccount >> name [

	^ name
]

{ #category : 'as yet unclassified' }
MailAccount >> name: anObject [

	name := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> outgoingHost [

	^ outgoingHost
]

{ #category : 'as yet unclassified' }
MailAccount >> outgoingHost: anObject [

	outgoingHost := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> outgoingPassword [

	^ outgoingPassword
]

{ #category : 'as yet unclassified' }
MailAccount >> outgoingPassword: anObject [

	outgoingPassword := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> outgoingPort [

	^ outgoingPort
]

{ #category : 'as yet unclassified' }
MailAccount >> outgoingPort: anObject [

	outgoingPort := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> outgoingSecurity [

	^ outgoingSecurity
]

{ #category : 'as yet unclassified' }
MailAccount >> outgoingSecurity: anObject [

	outgoingSecurity := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> outgoingUser [

	^ outgoingUser
]

{ #category : 'as yet unclassified' }
MailAccount >> outgoingUser: anObject [

	outgoingUser := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> realName [

	^ realName
]

{ #category : 'as yet unclassified' }
MailAccount >> realName: anObject [

	realName := anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> rebuildFolderTreeFrom: aMailboxCollection [

	aMailboxCollection do: [ :box | self ensureFolderTreeFor: box ]
]

{ #category : 'as yet unclassified' }
MailAccount >> refresh [

	self fetchFolder: self inbox
]

{ #category : 'as yet unclassified' }
MailAccount >> refreshFolders [

	incomingProtocol = #imap ifFalse: [ ^ self ].
	[
		[
			| before after |
			self announceStatus: 'Listing folders…' busy: true.
			before := (self allFolders collect: [ :f | f name ]) asSet.
			self rebuildFolderTreeFrom: (self backend fetchFolders select: [ :b | b isSelectable ]).
			after := (self allFolders collect: [ :f | f name ]) asSet.
			before = after ifFalse: [ self announce: (MailFoldersChanged account: self) ].
			self announceStatus: 'Idle' busy: false ]
			on: Error
			do: [ :e | self announceStatus: 'Folder list failed — ' , (self describeError: e) busy: false ] ]
		forkAt: Processor userBackgroundPriority
		named: 'imap folders ' , self displayName
]

{ #category : 'as yet unclassified' }
MailAccount >> sendMessage: aMailMessage onSuccess: aBlock onError: errBlock [

	[
		[
			self announceStatus: 'Sending…' busy: true.
			self sender send: aMailMessage.
			self announceStatus: 'Sent' busy: false.
			UIManager default defer: aBlock ]
			on: Error
			do: [ :e |
					self announceStatus: 'Send failed — ' , (self describeError: e) busy: false.
					UIManager default defer: [ errBlock value: e ] ] ]
		forkAt: Processor userBackgroundPriority
		named: 'mail send ' , self displayName
]

{ #category : 'as yet unclassified' }
MailAccount >> sender [

	^ SmtpSender on: self
]

{ #category : 'as yet unclassified' }
MailAccount >> unsubscribe: anObject [

	self announcer unsubscribe: anObject
]

{ #category : 'as yet unclassified' }
MailAccount >> when: anAnnouncementClass send: aSelector to: anObject [

	self announcer when: anAnnouncementClass send: aSelector to: anObject
]
