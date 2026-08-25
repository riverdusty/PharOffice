Class {
	#name : 'MailFolderTreeTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Mail-Tests',
	#package : 'PharOffice-Mail-Tests'
}

{ #category : 'as yet unclassified' }
MailFolderTreeTest >> imapAccountWithBoxes [

	| acc |
	acc := MailAccount new
		       incomingProtocol: #imap;
		       yourself.
	acc rebuildFolderTreeFrom: {
			(IMAPMailbox name: 'INBOX' delimiter: '.' flags: #(  )).
			(IMAPMailbox name: 'INBOX.Work' delimiter: '.' flags: #(  )).
			(IMAPMailbox name: 'INBOX.Work.2026' delimiter: '.' flags: #(  )).
			(IMAPMailbox name: 'Archive' delimiter: '.' flags: #(  )) }.
	^ acc
]

{ #category : 'as yet unclassified' }
MailFolderTreeTest >> testAllFoldersFlattens [

	self assert: self imapAccountWithBoxes allFolders size equals: 4
]

{ #category : 'as yet unclassified' }
MailFolderTreeTest >> testIdempotentRebuild [

	| acc |
	acc := self imapAccountWithBoxes.
	acc rebuildFolderTreeFrom: { (IMAPMailbox name: 'INBOX.Work' delimiter: '.' flags: #(  )) }.
	self assert: acc allFolders size equals: 4
]

{ #category : 'as yet unclassified' }
MailFolderTreeTest >> testLabelIsLeafButNameIsFullPath [

	| leaf |
	leaf := self imapAccountWithBoxes folderAtPath: 'INBOX.Work.2026'.
	self assert: leaf label equals: '2026'.
	self assert: leaf name equals: 'INBOX.Work.2026'
]

{ #category : 'as yet unclassified' }
MailFolderTreeTest >> testNesting [

	| acc |
	acc := self imapAccountWithBoxes.
	self assertCollection: ((acc folderAtPath: 'INBOX') subfolders collect: [ :f | f label ]) hasSameElements: #( 'Work' ).
	self assertCollection: ((acc folderAtPath: 'INBOX.Work') subfolders collect: [ :f | f label ]) hasSameElements: #( '2026' )
]

{ #category : 'as yet unclassified' }
MailFolderTreeTest >> testParentLink [

	self assert: (self imapAccountWithBoxes folderAtPath: 'INBOX.Work.2026') parent name equals: 'INBOX.Work'
]

{ #category : 'as yet unclassified' }
MailFolderTreeTest >> testTopLevelFolders [

	self assertCollection: (self imapAccountWithBoxes folders collect: [ :f | f label ]) hasSameElements: #( 'INBOX' 'Archive' )
]
