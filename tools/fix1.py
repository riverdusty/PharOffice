from genie import G
g = G()
g.method("MailClientPresenter", """messageSelectionChanged: item
	currentItem := item.
	item ifNil: [ bodyText text: ''. ^ self refreshButtons ].
	item seen ifFalse: [
		item seen: true.
		accountTree roots: self store accounts ].
	bodyText text: (self renderItem: item).
	self refreshButtons""")
g.report()
