#!/usr/bin/env python3
"""Tests for the nested IMAP folder tree building."""
from genie import G

g = G()
TP = "PharOffice-Mail-Tests"

g.klass("MailFolderTreeTest", "TestCase", TP)
g.method("MailFolderTreeTest", """imapAccountWithBoxes
	| acc |
	acc := MailAccount new incomingProtocol: #imap; yourself.
	acc rebuildFolderTreeFrom: {
		IMAPMailbox name: 'INBOX' delimiter: '.' flags: #(  ).
		IMAPMailbox name: 'INBOX.Work' delimiter: '.' flags: #(  ).
		IMAPMailbox name: 'INBOX.Work.2026' delimiter: '.' flags: #(  ).
		IMAPMailbox name: 'Archive' delimiter: '.' flags: #(  ) }.
	^ acc""")
g.method("MailFolderTreeTest", """testTopLevelFolders
	self assertCollection: (self imapAccountWithBoxes folders collect: [ :f | f label ])
		hasSameElements: #( 'INBOX' 'Archive' )""")
g.method("MailFolderTreeTest", """testNesting
	| acc |
	acc := self imapAccountWithBoxes.
	self assertCollection: ((acc folderAtPath: 'INBOX') subfolders collect: [ :f | f label ])
		hasSameElements: #( 'Work' ).
	self assertCollection: ((acc folderAtPath: 'INBOX.Work') subfolders collect: [ :f | f label ])
		hasSameElements: #( '2026' )""")
g.method("MailFolderTreeTest", """testParentLink
	self assert: (self imapAccountWithBoxes folderAtPath: 'INBOX.Work.2026') parent name equals: 'INBOX.Work'""")
g.method("MailFolderTreeTest", """testLabelIsLeafButNameIsFullPath
	| leaf |
	leaf := self imapAccountWithBoxes folderAtPath: 'INBOX.Work.2026'.
	self assert: leaf label equals: '2026'.
	self assert: leaf name equals: 'INBOX.Work.2026'""")
g.method("MailFolderTreeTest", """testIdempotentRebuild
	| acc |
	acc := self imapAccountWithBoxes.
	acc rebuildFolderTreeFrom: { IMAPMailbox name: 'INBOX.Work' delimiter: '.' flags: #(  ) }.
	self assert: acc allFolders size equals: 4""")
g.method("MailFolderTreeTest", """testAllFoldersFlattens
	self assert: self imapAccountWithBoxes allFolders size equals: 4""")

g.report()
