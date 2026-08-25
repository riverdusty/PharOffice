#!/usr/bin/env python3
"""Replace the ImapBackend stub with a real consumer of ZdcSecureIMAPClient,
wired behind the same fetchInto:/deleteItem: interface as Pop3Backend."""
from genie import G

g = G()
PKG = "PharOffice-Mail-Model"

g.method("ImapBackend", """fetchLimit
	^ 50""")
g.method("ImapBackend", """openClient
	| client addr |
	addr := NetNameResolver addressForName: account incomingHost timeout: 30.
	(addr isNil or: [ addr = SocketAddress zero ]) ifTrue: [
		^ self error: 'Cannot resolve ' , account incomingHost ].
	account incomingSecurity = #none
		ifTrue: [ client := IMAPClient new ]
		ifFalse: [ client := ZdcSecureIMAPClient new. client sniHost: account incomingHost ].
	client openOnHost: addr port: account incomingPort.
	client loginUser: account incomingUser password: account incomingPassword.
	^ client""")

# IMAP mailbox name for a folder (INBOX and server paths map 1:1 by name)
g.method("ImapBackend", """imapNameFor: aFolder
	^ aFolder name""")

# list server mailboxes as MailFolders on the account (selectable ones only)
g.method("ImapBackend", """fetchFolders
	| client boxes |
	client := self openClient.
	[ boxes := client mailboxes ]
	ensure: [ [ client logout. client close ] on: Error do: [ :e | ] ].
	^ boxes""")

# SELECT a mailbox and pull the most recent messages into aFolder
g.method("ImapBackend", """fetchInto: aFolder
	| client count items lo range results |
	client := self openClient.
	items := OrderedCollection new.
	[ count := client select: (self imapNameFor: aFolder).
	  count > 0 ifTrue: [
		lo := (count - self fetchLimit + 1) max: 1.
		range := lo printString , ':' , count printString.
		results := client fetch: range items: '(UID FLAGS BODY.PEEK[])'.
		results do: [ :fr |
			| item |
			item := MailItem fromRawSource: (fr rawData ifNil: [ '' ]).
			item uid: fr uid.
			item seen: fr isSeen.
			items addFirst: item ] ] ]
	ensure: [ [ client logout. client close ] on: Error do: [ :e | ] ].
	aFolder items: items.
	^ items""")

g.method("ImapBackend", """deleteItem: aMailItem
	| client |
	aMailItem uid ifNil: [ ^ self ].
	client := self openClient.
	[ client select: (self imapNameFor: aMailItem folder).
	  client deleteMessage: ('UID ' , aMailItem uid printString) ]
	ensure: [ [ client logout. client close ] on: Error do: [ :e | ] ]""")

g.method("ImapBackend", """fetchBodyFor: aMailItem
	^ aMailItem""")

# --- MailAccount: refresh the folder tree from the server (IMAP only) ---------
g.method("MailAccount", """refreshFolders
	incomingProtocol = #imap ifFalse: [ ^ self ].
	[ [ self announceStatus: 'Listing folders…' busy: true.
	   (self backend fetchFolders)
			select: [ :box | box isSelectable ]
			thenDo: [ :box | self ensureFolderNamed: box name ].
	   self announce: (MailFoldersChanged account: self).
	   self announceStatus: 'Idle' busy: false ]
	  on: Error
	  do: [ :e | self announceStatus: 'Folder list failed — ' , (self describeError: e) busy: false ] ]
		forkAt: Processor userBackgroundPriority named: 'imap folders ' , self displayName""")

# --- IMAP diagnostic (user runs with their creds; never prints the password) --
g.method("ImapBackend", """diagnose
	^ String streamContents: [ :out |
		| client boxes count |
		out nextPutAll: 'Connecting to '; nextPutAll: account incomingHost;
			nextPut: $:; print: account incomingPort; nextPutAll: ' (IMAP, security=';
			print: account incomingSecurity; nextPutAll: ')'; cr.
		[ client := self openClient.
		  out nextPutAll: 'Login OK. Capabilities: '; nextPutAll: (' ' join: client capabilities); cr.
		  boxes := client mailboxes.
		  out nextPutAll: 'LIST OK — '; print: boxes size; nextPutAll: ' mailboxes:'; cr.
		  boxes do: [ :b | out nextPutAll: '  '; nextPutAll: b name;
			nextPutAll: (b isSelectable ifTrue: [ '' ] ifFalse: [ '  (\\Noselect)' ]); cr ].
		  count := client select: 'INBOX'.
		  out nextPutAll: 'SELECT INBOX OK — '; print: count; nextPutAll: ' messages'; cr.
		  client logout ]
		on: Error
		do: [ :e | out nextPutAll: 'FAILED: '; nextPutAll: e class name;
			nextPutAll: ' -> '; nextPutAll: (e messageText ifNil: [ '' ]); cr ].
		[ client ifNotNil: [ client close ] ] on: Error do: [ :e2 | ] ]""")
g.method("MailAccount", """diagnoseImap
	^ (ImapBackend on: self) diagnose""")

g.report()
