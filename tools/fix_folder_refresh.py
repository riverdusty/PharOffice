from genie import G
g = G()

# 1) announce MailFoldersChanged ONLY when the folder set actually changed
g.method("MailAccount", """refreshFolders
	incomingProtocol = #imap ifFalse: [ ^ self ].
	[ [ | before after |
	   self announceStatus: 'Listing folders…' busy: true.
	   before := (self allFolders collect: [ :f | f name ]) asSet.
	   self rebuildFolderTreeFrom: ((self backend fetchFolders) select: [ :b | b isSelectable ]).
	   after := (self allFolders collect: [ :f | f name ]) asSet.
	   before = after ifFalse: [ self announce: (MailFoldersChanged account: self) ].
	   self announceStatus: 'Idle' busy: false ]
	  on: Error
	  do: [ :e | self announceStatus: 'Folder list failed — ' , (self describeError: e) busy: false ] ]
		forkAt: Processor userBackgroundPriority named: 'imap folders ' , self displayName""")

# 2) folder CONTENTS changed: refresh table + non-destructive tree redraw (no collapse)
g.method("MailClientPresenter", """onFolderChanged: ann
	UIManager default defer: [
		(currentFolder notNil and: [ currentFolder == ann folder ]) ifTrue: [ self refreshTable ].
		accountTree refresh ]""")

# 3) marking a message seen: redraw labels without resetting roots (no collapse)
g.method("MailClientPresenter", """messageSelectionChanged: item
	currentItem := item.
	item ifNil: [ bodyText text: ''. ^ self refreshButtons ].
	item seen ifFalse: [
		item seen: true.
		accountTree refresh ].
	bodyText text: (self renderItem: item).
	self refreshButtons""")

# 4) folder STRUCTURE changed (now rare): rebuild roots and expand all levels
g.method("MailClientPresenter", """onFoldersChanged: ann
	UIManager default defer: [ accountTree roots: self store accounts. accountTree expandAll ]""")

g.report()
