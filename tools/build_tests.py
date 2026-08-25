#!/usr/bin/env python3
"""Build PharOffice-Mail-Tests."""
from genie import G

g = G()
PKG = "PharOffice-Mail-Tests"

# tidy any leftover demo windows
g.ev("(SpWindowPresenter allSubInstances select: [:w | [ #('PharOffice Mail' 'Mail Account' 'Compose Message' 'Mail Accounts') includes: w title ] on: Error do: [:e| false]]) do: [:w | [w close] on: Error do: [:e|]]. 'ok'")

RAW = ("String crlf join: { 'From: Alice <alice@example.com>'. "
       "'To: bob@example.com, carol@example.com'. 'Subject: Hi there'. "
       "'Date: Mon, 27 Jul 2026 10:00:00 +0000'. ''. 'Line one.'. 'Line two.' }")

# ---------------------------------------------------------------- item parsing
g.klass("MailItemParsingTest", "TestCase", PKG)
g.method("MailItemParsingTest", f"rawMessage\n\t^ {RAW}")
g.method("MailItemParsingTest", """testSubject
	| item |
	item := MailItem fromRawSource: self rawMessage.
	self assert: item subject equals: 'Hi there'""")
g.method("MailItemParsingTest", """testFrom
	| item |
	item := MailItem fromRawSource: self rawMessage.
	self assert: (item fromField includesSubstring: 'alice@example.com')""")
g.method("MailItemParsingTest", """testBody
	| item |
	item := MailItem fromRawSource: self rawMessage.
	self assert: (item bodyText includesSubstring: 'Line one.').
	self assert: (item bodyText includesSubstring: 'Line two.')""")
g.method("MailItemParsingTest", """testDisplayFallbacks
	| item |
	item := MailItem fromRawSource: (String crlf join: { 'From: '. 'Subject: '. ''. 'body' }).
	self assert: item displaySubject equals: '(no subject)'.
	self assert: item displayFrom equals: '(unknown)'""")
g.method("MailItemParsingTest", """testSeenDefaultsFalse
	self deny: (MailItem fromRawSource: self rawMessage) seen""")

# ---------------------------------------------------------------- composer
g.klass("MailComposerTest", "TestCase", PKG)
g.method("MailComposerTest", """testRoundTrip
	| c item |
	c := MailComposer new.
	c fromAddress: 'me@here.org'; toField: 'you@there.org'; subjectField: 'Meeting'; bodyText: 'See you at 3.'.
	item := MailItem fromRawSource: c message text.
	self assert: item subject equals: 'Meeting'.
	self assert: (item toField includesSubstring: 'you@there.org').
	self assert: (item bodyText includesSubstring: 'See you at 3.')""")
g.method("MailComposerTest", """testCcOmittedWhenEmpty
	| c |
	c := MailComposer new.
	c toField: 'you@there.org'; subjectField: 'x'; bodyText: 'y'.
	self deny: (c message hasFieldNamed: 'cc')""")
g.method("MailComposerTest", """testCcIncludedWhenPresent
	| c |
	c := MailComposer new.
	c toField: 'you@there.org'; ccField: 'cc@there.org'; subjectField: 'x'; bodyText: 'y'.
	self assert: (c message hasFieldNamed: 'cc')""")
g.method("MailComposerTest", """testReplyPrefixesSubject
	| item c |
	item := MailItem fromRawSource: (String crlf join: { 'From: a@b.c'. 'Subject: Hello'. ''. 'hi' }).
	c := MailComposer replyTo: item from: 'me@here.org'.
	self assert: (c subjectField beginsWith: 'Re:').
	self assert: (c toField includesSubstring: 'a@b.c')""")
g.method("MailComposerTest", """testReplyDoesNotDoubleRe
	| item c |
	item := MailItem fromRawSource: (String crlf join: { 'From: a@b.c'. 'Subject: Re: Hello'. ''. 'hi' }).
	c := MailComposer replyTo: item from: 'me@here.org'.
	self assert: (c subjectField occurrencesOf: $:) equals: 1""")

# ---------------------------------------------------------------- account/ston
g.klass("MailAccountTest", "TestCase", PKG)
g.method("MailAccountTest", """sampleAccount
	^ MailAccount new
		name: 'Work'; email: 'me@here.org'; realName: 'Me';
		incomingProtocol: #pop3; incomingHost: 'pop.here.org'; incomingPort: 995;
		incomingSecurity: #ssl; incomingUser: 'me'; incomingPassword: 's3cret';
		outgoingHost: 'smtp.here.org'; outgoingPort: 587; outgoingSecurity: #starttls;
		outgoingUser: 'me'; outgoingPassword: 's3cret'; yourself""")
g.method("MailAccountTest", """testStonRoundTrip
	| a b |
	a := self sampleAccount.
	b := MailAccount fromStonDictionary: a asStonDictionary.
	self assert: b name equals: 'Work'.
	self assert: b email equals: 'me@here.org'.
	self assert: b incomingPort equals: 995.
	self assert: b incomingSecurity equals: #ssl.
	self assert: b outgoingSecurity equals: #starttls""")
g.method("MailAccountTest", """testStonTextRoundTrip
	| a text b |
	a := self sampleAccount.
	text := STON toString: a asStonDictionary.
	b := MailAccount fromStonDictionary: (STON fromString: text).
	self assert: b incomingProtocol equals: #pop3.
	self assert: b outgoingPort equals: 587""")
g.method("MailAccountTest", """testInboxCreatedOnce
	| a |
	a := self sampleAccount.
	self assert: a inbox == a inbox.
	self assert: a inbox name equals: 'INBOX'""")
g.method("MailAccountTest", """testBackendSelectionPop3
	self assert: (self sampleAccount backend isKindOf: Pop3Backend)""")
g.method("MailAccountTest", """testBackendSelectionImap
	| a |
	a := self sampleAccount incomingProtocol: #imap; yourself.
	self assert: (a backend isKindOf: ImapBackend)""")
g.method("MailAccountTest", """testStatusAnnouncement
	| a seen |
	a := self sampleAccount.
	seen := nil.
	a when: MailAccountStatusChanged send: #value: to: [ :ann | seen := ann status ].
	a announceStatus: 'Working' busy: true.
	self assert: seen equals: 'Working'""")

# ---------------------------------------------------------------- folder
g.klass("MailFolderTest", "TestCase", PKG)
g.method("MailFolderTest", """testUnreadCount
	| f |
	f := MailFolder named: 'INBOX' account: nil.
	f addItem: (MailItem fromRawSource: 'From: a@b.c
Subject: 1

x').
	f addItem: (MailItem fromRawSource: 'From: a@b.c
Subject: 2

y').
	self assert: f unreadCount equals: 2.
	f items first seen: true.
	self assert: f unreadCount equals: 1""")
g.method("MailFolderTest", """testDisplayNameShowsUnread
	| f |
	f := MailFolder named: 'INBOX' account: nil.
	f addItem: (MailItem fromRawSource: 'From: a@b.c
Subject: 1

x').
	self assert: (f displayName includesSubstring: '(1)')""")
g.method("MailFolderTest", """testAddItemSetsFolderBackpointer
	| f item |
	f := MailFolder named: 'INBOX' account: nil.
	item := MailItem fromRawSource: 'From: a@b.c
Subject: 1

x'.
	f addItem: item.
	self assert: item folder == f""")

# ---------------------------------------------------------------- smtp sender
g.klass("SmtpSenderTest", "TestCase", PKG)
g.method("SmtpSenderTest", """testAddressesInSingle
	| s addrs |
	s := SmtpSender on: nil.
	addrs := s addressesIn: 'bob@example.com'.
	self assert: (addrs anySatisfy: [ :a | a includesSubstring: 'bob@example.com' ])""")
g.method("SmtpSenderTest", """testAddressesInMultiple
	| s addrs |
	s := SmtpSender on: nil.
	addrs := s addressesIn: 'bob@example.com, carol@example.com'.
	self assert: addrs size equals: 2""")
g.method("SmtpSenderTest", """testAddressesInEmpty
	self assert: ((SmtpSender on: nil) addressesIn: '') isEmpty""")

g.report()
