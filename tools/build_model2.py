#!/usr/bin/env python3
"""Build MailAccount, MailStore, MailComposer, Pop3Backend."""
from genie import G

g = G()
PKG = "PharOffice-Mail-Model"

# ------------------------------------------------------------------- MailAccount
g.klass("MailAccount", "Object", PKG,
        ["name", "email", "realName",
         "incomingProtocol", "incomingHost", "incomingPort", "incomingSecurity",
         "incomingUser", "incomingPassword",
         "outgoingHost", "outgoingPort", "outgoingSecurity",
         "outgoingUser", "outgoingPassword",
         "folders", "announcer"])
g.method("MailAccount", """initialize
	super initialize.
	folders := OrderedCollection new.
	incomingProtocol := #pop3.
	incomingSecurity := #ssl.
	outgoingSecurity := #starttls.
	realName := ''""")
# --- plain accessors
for slot in ["name", "email", "realName",
             "incomingProtocol", "incomingHost", "incomingPort", "incomingSecurity",
             "incomingUser", "incomingPassword",
             "outgoingHost", "outgoingPort", "outgoingSecurity",
             "outgoingUser", "outgoingPassword"]:
    g.method("MailAccount", f"{slot}\n\t^ {slot}")
    g.method("MailAccount", f"{slot}: anObject\n\t{slot} := anObject")

g.method("MailAccount", "folders\n\t^ folders")
g.method("MailAccount", "displayName\n\t^ (name isNil or: [ name isEmpty ]) ifTrue: [ email ifNil: [ '(new account)' ] ] ifFalse: [ name ]")

# --- announcer
g.method("MailAccount", "announcer\n\t^ announcer ifNil: [ announcer := Announcer new ]")
g.method("MailAccount", "announce: anAnnouncement\n\tself announcer announce: anAnnouncement")
g.method("MailAccount", "when: anAnnouncementClass send: aSelector to: anObject\n\tself announcer when: anAnnouncementClass send: aSelector to: anObject")
g.method("MailAccount", "unsubscribe: anObject\n\tself announcer unsubscribe: anObject")
g.method("MailAccount", """announceStatus: aString busy: aBoolean
	self announce: (MailAccountStatusChanged account: self status: aString busy: aBoolean)""")

# --- folders
g.method("MailAccount", """folderNamed: aString
	^ folders detect: [ :f | f name = aString ] ifNone: [ nil ]""")
g.method("MailAccount", """ensureFolderNamed: aString
	^ (self folderNamed: aString) ifNil: [
		| f |
		f := MailFolder named: aString account: self.
		folders add: f.
		self announce: (MailFoldersChanged account: self).
		f ]""")
g.method("MailAccount", "inbox\n\t^ self ensureFolderNamed: 'INBOX'")

# --- backend + sender
g.method("MailAccount", """backend
	incomingProtocol = #imap ifTrue: [ ^ ImapBackend on: self ].
	^ Pop3Backend on: self""")
g.method("MailAccount", "sender\n\t^ SmtpSender on: self")

# --- operations (run the network work on a background process, marshal to UI)
g.method("MailAccount", """refresh
	[ [ self announceStatus: 'Fetching mail...' busy: true.
	   self backend fetchInto: self inbox.
	   self announce: (MailFolderChanged account: self folder: self inbox).
	   self announceStatus: 'Idle' busy: false ]
	  on: Error
	  do: [ :e | self announceStatus: 'Error: ' , e messageText busy: false ] ]
		forkAt: Processor userBackgroundPriority named: 'mail refresh ' , self displayName""")
g.method("MailAccount", """sendMessage: aMailMessage onSuccess: aBlock onError: errBlock
	[ [ self announceStatus: 'Sending...' busy: true.
	   self sender send: aMailMessage.
	   self announceStatus: 'Sent' busy: false.
	   UIManager default defer: aBlock ]
	  on: Error
	  do: [ :e | self announceStatus: 'Send failed: ' , e messageText busy: false.
	           UIManager default defer: [ errBlock value: e ] ] ]
		forkAt: Processor userBackgroundPriority named: 'mail send ' , self displayName""")
g.method("MailAccount", """deleteItem: aMailItem
	[ [ self backend deleteItem: aMailItem.
	   aMailItem folder removeItem: aMailItem.
	   self announce: (MailFolderChanged account: self folder: aMailItem folder) ]
	  on: Error
	  do: [ :e | self announceStatus: 'Delete failed: ' , e messageText busy: false ] ]
		forkAt: Processor userBackgroundPriority named: 'mail delete'""")

# --- STON persistence: only store config, never live folders/announcer
g.method("MailAccount", """asStonDictionary
	^ OrderedDictionary new
		at: #name put: name; at: #email put: email; at: #realName put: realName;
		at: #incomingProtocol put: incomingProtocol; at: #incomingHost put: incomingHost;
		at: #incomingPort put: incomingPort; at: #incomingSecurity put: incomingSecurity;
		at: #incomingUser put: incomingUser; at: #incomingPassword put: incomingPassword;
		at: #outgoingHost put: outgoingHost; at: #outgoingPort put: outgoingPort;
		at: #outgoingSecurity put: outgoingSecurity; at: #outgoingUser put: outgoingUser;
		at: #outgoingPassword put: outgoingPassword;
		yourself""")
g.method("MailAccount class", """fromStonDictionary: aDict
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
	^ a""")

# --------------------------------------------------------------------- MailStore
g.klass("MailStore", "Object", PKG, ["accounts"])
g.method("MailStore", "initialize\n\tsuper initialize.\n\taccounts := OrderedCollection new")
g.method("MailStore", "accounts\n\t^ accounts")
g.method("MailStore", """addAccount: anAccount
	accounts add: anAccount.
	self save.
	^ anAccount""")
g.method("MailStore", """removeAccount: anAccount
	accounts remove: anAccount ifAbsent: [ ].
	self save""")
g.method("MailStore class", """default
	^ Default ifNil: [ Default := self load ]""")
g.method("MailStore class", """reset
	Default := nil""")
g.method("MailStore class", "filePath\n\t^ (Smalltalk imageDirectory / 'pharoffice-mail-accounts.ston')")
g.method("MailStore", """save
	| dicts |
	dicts := accounts collect: [ :a | a asStonDictionary ].
	self class filePath writeStreamDo: [ :s | STON put: dicts asArray onStream: s ]""")
g.method("MailStore class", """load
	| store path |
	store := self new.
	path := self filePath.
	path exists ifTrue: [
		[ | dicts |
		  dicts := path readStreamDo: [ :s | STON fromStream: s ].
		  dicts do: [ :d | store accounts add: (MailAccount fromStonDictionary: d) ] ]
		on: Error do: [ :e | ] ].
	^ store""")
# class-var Default
g.evp("MailStore Default classVar",
      "MailStore class instanceVariableNames: ''. MailStore addClassVarNamed: #Default. true")

# ------------------------------------------------------------------- MailComposer
# Builds a plain-text (optionally with headers) RFC822 MailMessage for sending.
g.klass("MailComposer", "Object", PKG,
        ["fromAddress", "toField", "ccField", "bccField", "subjectField", "bodyText"])
for slot in ["fromAddress", "toField", "ccField", "bccField", "subjectField", "bodyText"]:
    g.method("MailComposer", f"{slot}\n\t^ {slot}")
    g.method("MailComposer", f"{slot}: anObject\n\t{slot} := anObject")
g.method("MailComposer class", "new\n\t^ super new initialize; yourself")
g.method("MailComposer", """initialize
	toField := ''. ccField := ''. bccField := ''. subjectField := ''. bodyText := ''""")
g.method("MailComposer", """message
	| m |
	m := MailMessage empty.
	fromAddress ifNotNil: [ :f | m setField: 'from' toString: f ].
	m setField: 'to' toString: (toField ifNil: [ '' ]).
	(ccField notNil and: [ ccField notEmpty ]) ifTrue: [ m setField: 'cc' toString: ccField ].
	(bccField notNil and: [ bccField notEmpty ]) ifTrue: [ m setField: 'bcc' toString: bccField ].
	m setField: 'subject' toString: (subjectField ifNil: [ '' ]).
	m setField: 'date' toString: MailMessage dateStampNow.
	m setField: 'content-type' toString: 'text/plain; charset=utf-8'.
	m setField: 'mime-version' toString: '1.0'.
	m body: (MIMEDocument contentType: 'text/plain' content: (bodyText ifNil: [ '' ])).
	^ m""")
g.method("MailComposer class", """replyTo: aMailItem from: fromAddr
	| c subj |
	c := self new.
	c fromAddress: fromAddr.
	c toField: aMailItem fromField.
	subj := aMailItem subject.
	(subj asLowercase beginsWith: 're:') ifFalse: [ subj := 'Re: ' , subj ].
	c subjectField: subj.
	c bodyText: (String cr , String cr , '> ' ,
		(aMailItem bodyText copyReplaceAll: String lf with: String lf , '> ')).
	^ c""")

# ------------------------------------------------------------------- Pop3Backend
g.klass("Pop3Backend", "Object", PKG, ["account"])
g.method("Pop3Backend", "account\n\t^ account")
g.method("Pop3Backend", "account: anAccount\n\taccount := anAccount")
g.method("Pop3Backend class", "on: anAccount\n\t^ self new account: anAccount; yourself")
g.method("Pop3Backend", """openClient
	| client |
	client := account incomingSecurity = #none
		ifTrue: [ POP3Client openOnHostNamed: account incomingHost port: account incomingPort ]
		ifFalse: [ ZdcSecurePOP3Client openOnHostNamed: account incomingHost port: account incomingPort ].
	client loginUser: account incomingUser password: account incomingPassword.
	^ client""")
# Fetch all messages currently on the server into aFolder (POP3 has one mailbox).
g.method("Pop3Backend", """fetchInto: aFolder
	| client count items |
	client := self openClient.
	items := OrderedCollection new.
	[ count := client messageCount.
	  count to: 1 by: -1 do: [ :n |
		| raw item |
		raw := client retrieveMessage: n.
		item := (raw isKindOf: MailMessage)
			ifTrue: [ MailItem fromMailMessage: raw ]
			ifFalse: [ MailItem fromRawSource: raw asString ].
		item uid: n.
		items add: item ].
	  client quit ]
	ensure: [ [ client close ] on: Error do: [ :e | ] ].
	aFolder items: items.
	^ items""")
g.method("Pop3Backend", """deleteItem: aMailItem
	| client |
	aMailItem uid ifNil: [ ^ self ].
	client := self openClient.
	[ client deleteMessage: aMailItem uid. client quit ]
	ensure: [ [ client close ] on: Error do: [ :e | ] ]""")
# for parity with the (future) IMAP backend; POP3 already has the full source
g.method("Pop3Backend", "fetchBodyFor: aMailItem\n\t^ aMailItem")

g.report()
