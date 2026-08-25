from genie import G
g = G()
g.method("MailComposePresenter", """fieldRow: aString input: aPresenter
	| row |
	row := SpBoxLayout newLeftToRight.
	row spacing: 6.
	row add: (self newLabel label: aString) withConstraints: [ :c | c width: 70 ].
	row add: aPresenter.
	^ row""")
g.method("MailComposePresenter", """defaultLayout
	^ SpBoxLayout newTopToBottom
		spacing: 4;
		add: (self fieldRow: 'From:' input: accountDrop) expand: false;
		add: (self fieldRow: 'To:' input: toInput) expand: false;
		add: (self fieldRow: 'Cc:' input: ccInput) expand: false;
		add: (self fieldRow: 'Subject:' input: subjectInput) expand: false;
		add: bodyText;
		add: (SpBoxLayout newLeftToRight
			spacing: 6;
			add: statusLabel;
			addLast: cancelButton expand: false;
			addLast: sendButton expand: false;
			yourself) expand: false;
		yourself""")
g.report()
