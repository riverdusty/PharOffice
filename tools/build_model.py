#!/usr/bin/env python3
"""Build the PharOffice-Mail-Model package in the live image via Genie."""
from genie import G

g = G()
PKG = "PharOffice-Mail-Model"

# ---------------------------------------------------------------- announcements
g.klass("MailAnnouncement", "Announcement", PKG, ["account"])
g.method("MailAnnouncement", "account\n\t^ account")
g.method("MailAnnouncement", "account: anAccount\n\taccount := anAccount")
g.method("MailAnnouncement class", "account: anAccount\n\t^ self new account: anAccount; yourself")

# folders list of an account changed (added/removed folder)
g.klass("MailFoldersChanged", "MailAnnouncement", PKG)
# a folder's item list changed (fetched/deleted messages)
g.klass("MailFolderChanged", "MailAnnouncement", PKG, ["folder"])
g.method("MailFolderChanged", "folder\n\t^ folder")
g.method("MailFolderChanged", "folder: aFolder\n\tfolder := aFolder")
g.method("MailFolderChanged class", "account: anAccount folder: aFolder\n\t^ self new account: anAccount; folder: aFolder; yourself")
# transient status text for an account (busy / error / idle)
g.klass("MailAccountStatusChanged", "MailAnnouncement", PKG, ["status", "busy"])
g.method("MailAccountStatusChanged", "status\n\t^ status")
g.method("MailAccountStatusChanged", "status: aString\n\tstatus := aString")
g.method("MailAccountStatusChanged", "busy\n\t^ busy ifNil: [ false ]")
g.method("MailAccountStatusChanged", "busy: aBoolean\n\tbusy := aBoolean")
g.method("MailAccountStatusChanged class",
         "account: anAccount status: aString busy: aBoolean\n\t^ self new account: anAccount; status: aString; busy: aBoolean; yourself")

# ---------------------------------------------------------------------- MailItem
g.klass("MailItem", "Object", PKG,
        ["uid", "subject", "fromField", "toField", "date", "seen", "flagged",
         "size", "rawSource", "message", "folder"])
g.method("MailItem", "uid\n\t^ uid")
g.method("MailItem", "uid: anObject\n\tuid := anObject")
g.method("MailItem", "folder\n\t^ folder")
g.method("MailItem", "folder: aFolder\n\tfolder := aFolder")
g.method("MailItem", "seen\n\t^ seen ifNil: [ false ]")
g.method("MailItem", "seen: aBoolean\n\tseen := aBoolean")
g.method("MailItem", "flagged\n\t^ flagged ifNil: [ false ]")
g.method("MailItem", "flagged: aBoolean\n\tflagged := aBoolean")
g.method("MailItem", "size\n\t^ size ifNil: [ rawSource ifNil: [ 0 ] ifNotNil: [ rawSource size ] ]")
g.method("MailItem", "size: anInteger\n\tsize := anInteger")
g.method("MailItem", "rawSource\n\t^ rawSource")
g.method("MailItem",
         "rawSource: aString\n\trawSource := aString.\n\tmessage := nil")
# lazily parse the RFC822 source into a MailMessage
g.method("MailItem",
         "message\n\t^ message ifNil: [ message := rawSource\n\t\tifNil: [ MailMessage empty ]\n\t\tifNotNil: [ [ MailMessage fromRfc822: rawSource ] on: Error do: [ :e | MailMessage empty ] ] ]")
g.method("MailItem",
         "subject\n\t^ subject ifNil: [ subject := (self headerValue: 'subject') ]")
g.method("MailItem",
         "fromField\n\t^ fromField ifNil: [ fromField := (self headerValue: 'from') ]")
g.method("MailItem",
         "toField\n\t^ toField ifNil: [ toField := (self headerValue: 'to') ]")
g.method("MailItem",
         "headerValue: aName\n\t^ [ (self message fieldNamed: aName ifAbsent: [ nil ])\n\t\tifNil: [ '' ] ifNotNil: [ :f | f mainValue ] ] on: Error do: [ :e | '' ]")
g.method("MailItem",
         "date\n\t^ date ifNil: [ date := [ self message date ] on: Error do: [ :e | nil ] ]")
g.method("MailItem", "date: aDate\n\tdate := aDate")
# best-effort plain-text body for display
g.method("MailItem",
         "bodyText\n\t^ [ self message bodyTextFormatted asString ]\n\t\ton: Error\n\t\tdo: [ :e | [ self message bodyText ] on: Error do: [ :e2 | self rawSource ifNil: [ '' ] ] ]")
g.method("MailItem",
         "displayFrom\n\t| f |\n\tf := self fromField.\n\t^ (f isNil or: [ f isEmpty ]) ifTrue: [ '(unknown)' ] ifFalse: [ f ]")
g.method("MailItem",
         "displaySubject\n\t| s |\n\ts := self subject.\n\t^ (s isNil or: [ s isEmpty ]) ifTrue: [ '(no subject)' ] ifFalse: [ s ]")
g.method("MailItem class",
         "fromRawSource: aString\n\t^ self new rawSource: aString; yourself")
g.method("MailItem class",
         "fromMailMessage: aMailMessage\n\t^ self fromRawSource: aMailMessage text")

# -------------------------------------------------------------------- MailFolder
g.klass("MailFolder", "Object", PKG,
        ["name", "account", "items", "specialUse"])
g.method("MailFolder", "initialize\n\tsuper initialize.\n\titems := OrderedCollection new")
g.method("MailFolder", "name\n\t^ name")
g.method("MailFolder", "name: aString\n\tname := aString")
g.method("MailFolder", "account\n\t^ account")
g.method("MailFolder", "account: anAccount\n\taccount := anAccount")
g.method("MailFolder", "specialUse\n\t^ specialUse")
g.method("MailFolder", "specialUse: aSymbol\n\tspecialUse := aSymbol")
g.method("MailFolder", "items\n\t^ items")
g.method("MailFolder",
         "items: aCollection\n\titems := aCollection asOrderedCollection.\n\titems do: [ :i | i folder: self ]")
g.method("MailFolder",
         "addItem: aMailItem\n\taMailItem folder: self.\n\titems addFirst: aMailItem.\n\t^ aMailItem")
g.method("MailFolder", "removeItem: aMailItem\n\titems remove: aMailItem ifAbsent: [ ]")
g.method("MailFolder", "size\n\t^ items size")
g.method("MailFolder",
         "unreadCount\n\t^ items count: [ :i | i seen not ]")
g.method("MailFolder",
         "displayName\n\t^ self unreadCount > 0\n\t\tifTrue: [ name , ' (' , self unreadCount printString , ')' ]\n\t\tifFalse: [ name ]")
g.method("MailFolder class",
         "named: aString account: anAccount\n\t^ self new name: aString; account: anAccount; yourself")

# ----------------------------------------------------------------- SmtpSender
g.klass("SmtpSender", "Object", PKG, ["account"])
g.method("SmtpSender", "account\n\t^ account")
g.method("SmtpSender", "account: anAccount\n\taccount := anAccount")
g.method("SmtpSender class", "on: anAccount\n\t^ self new account: anAccount; yourself")
# Send a raw RFC822 message text from `fromAddr` to a collection of recipient addresses.
g.method("SmtpSender", """sendText: messageText from: fromAddr to: recipients
	| client secure |
	secure := account outgoingSecurity.
	client := (secure = #none)
		ifTrue: [ SMTPClient openOnHostNamed: account outgoingHost port: account outgoingPort ]
		ifFalse: [ self openSecureClient ].
	[
		account outgoingUser
			ifNotNil: [ :u |
				client user: u.
				client password: account outgoingPassword ].
		client login.
		client mailFrom: fromAddr to: recipients asArray text: messageText.
		client quit ]
	ensure: [ [ client close ] on: Error do: [ :e | ] ]""")
g.method("SmtpSender", """openSecureClient
	| client addr |
	client := ZdcSecureSMTPClient new.
	account outgoingSecurity = #starttls
		ifTrue: [ client useStartTLS ]
		ifFalse: [ client useSSL ].
	addr := NetNameResolver addressForName: account outgoingHost timeout: 30.
	(addr isNil or: [ addr = SocketAddress zero ])
		ifTrue: [ ^ self error: 'Cannot resolve ' , account outgoingHost ].
	client openOnHost: addr port: account outgoingPort.
	^ client""")
# Convenience: send a MailMessage built by MailComposer.
g.method("SmtpSender", """send: aMailMessage
	| recips |
	recips := OrderedCollection new.
	recips addAll: (self addressesIn: aMailMessage to).
	recips addAll: (self addressesIn: aMailMessage cc).
	recips addAll: (self addressesIn: aMailMessage bcc).
	^ self sendText: aMailMessage text from: account email to: recips""")
g.method("SmtpSender", """addressesIn: aString
	(aString isNil or: [ aString isEmpty ]) ifTrue: [ ^ #() ].
	^ [ (MailAddressParser addressesIn: aString) ]
		on: Error
		do: [ :e | (aString substrings: ',;') collect: [ :s | s trimBoth ] ]""")

g.report()
