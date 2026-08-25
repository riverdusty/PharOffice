#!/usr/bin/env python3
"""Nested folder hierarchy: MailFolder gains subfolders/parent/label; MailAccount
builds the tree from IMAP mailbox paths + delimiter."""
from genie import G

g = G()
PKG = "PharOffice-Mail-Model"

# --- MailFolder: add tree structure (keep existing name/account/items/specialUse)
g.klass("MailFolder", "Object", PKG,
        ["name", "account", "items", "specialUse", "subfolders", "parent", "label"])
g.method("MailFolder", """initialize
	super initialize.
	items := OrderedCollection new.
	subfolders := OrderedCollection new""")
g.method("MailFolder", "subfolders\n\t^ subfolders ifNil: [ subfolders := OrderedCollection new ]")
g.method("MailFolder", "parent\n\t^ parent")
g.method("MailFolder", "parent: aFolder\n\tparent := aFolder")
g.method("MailFolder", "label\n\t^ label ifNil: [ name ]")
g.method("MailFolder", "label: aString\n\tlabel := aString")
g.method("MailFolder", "hasSubfolders\n\t^ self subfolders notEmpty")
g.method("MailFolder", """addSubfolder: aFolder
	aFolder parent: self.
	self subfolders addLast: aFolder.
	^ aFolder""")
g.method("MailFolder", """allFoldersDo: aBlock
	aBlock value: self.
	self subfolders do: [ :sub | sub allFoldersDo: aBlock ]""")
# display: leaf label + unread count
g.method("MailFolder", """displayName
	| base |
	base := self label.
	^ self unreadCount > 0
		ifTrue: [ base , ' (' , self unreadCount printString , ')' ]
		ifFalse: [ base ]""")

# --- MailAccount: build/walk the folder tree ---------------------------------
g.method("MailAccount", """allFolders
	"All folders, flattened depth-first (top-level + nested)."
	| all |
	all := OrderedCollection new.
	folders do: [ :f | f allFoldersDo: [ :each | all add: each ] ].
	^ all""")
g.method("MailAccount", """folderAtPath: aPath
	^ self allFolders detect: [ :f | f name = aPath ] ifNone: [ nil ]""")
g.method("MailAccount", """ensureFolderAtPath: aPath label: aLabel parent: parentFolder
	^ (self folderAtPath: aPath) ifNil: [
		| folder |
		folder := MailFolder named: aPath account: self.
		folder label: aLabel.
		parentFolder
			ifNil: [ folders addLast: folder ]
			ifNotNil: [ parentFolder addSubfolder: folder ].
		folder ]""")
# create every ancestor of a mailbox path, then the mailbox itself
g.method("MailAccount", """ensureFolderTreeFor: aMailbox
	| comps delim pathSoFar parentFolder |
	comps := aMailbox pathComponents.
	delim := (aMailbox delimiter isNil or: [ aMailbox delimiter isEmpty ])
		ifTrue: [ '/' ] ifFalse: [ aMailbox delimiter ].
	parentFolder := nil.
	pathSoFar := ''.
	comps doWithIndex: [ :comp :i |
		pathSoFar := i = 1 ifTrue: [ comp ] ifFalse: [ pathSoFar , delim , comp ].
		parentFolder := self ensureFolderAtPath: pathSoFar label: comp parent: parentFolder ].
	^ parentFolder""")

# keep flat helper consistent: ensureFolderNamed: is a top-level, label = name
g.method("MailAccount", """ensureFolderNamed: aString
	^ (self folderAtPath: aString) ifNil: [
		| f |
		f := MailFolder named: aString account: self.
		f label: aString.
		folders addLast: f.
		self announce: (MailFoldersChanged account: self).
		f ]""")

# rebuild the folder tree from a fresh IMAP mailbox list
g.method("MailAccount", """rebuildFolderTreeFrom: aMailboxCollection
	aMailboxCollection do: [ :box | self ensureFolderTreeFor: box ]""")

g.method("MailAccount", """refreshFolders
	incomingProtocol = #imap ifFalse: [ ^ self ].
	[ [ self announceStatus: 'Listing folders…' busy: true.
	   self rebuildFolderTreeFrom: ((self backend fetchFolders) select: [ :b | b isSelectable ]).
	   self announce: (MailFoldersChanged account: self).
	   self announceStatus: 'Idle' busy: false ]
	  on: Error
	  do: [ :e | self announceStatus: 'Folder list failed — ' , (self describeError: e) busy: false ] ]
		forkAt: Processor userBackgroundPriority named: 'imap folders ' , self displayName""")

g.report()
