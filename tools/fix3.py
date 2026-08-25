from genie import G
g = G()
# unique label presenter per cell so the grid can't dedupe identical strings
g.method("MailAccountDialog", """lbl: aString
	^ self newLabel label: aString""")
g.method("MailAccountDialog", """defaultLayout
	| grid |
	grid := SpGridLayout new
		beColumnNotHomogeneous;
		column: 2 expand: true;
		columnSpacing: 6; rowSpacing: 4;
		add: (self lbl: 'Account name:') at: 1 @ 1; add: nameInput at: 2 @ 1;
		add: (self lbl: 'Email address:') at: 1 @ 2; add: emailInput at: 2 @ 2;
		add: (self lbl: 'Your name:') at: 1 @ 3; add: realNameInput at: 2 @ 3;
		add: (self sectionLabel: 'Incoming mail') at: 1 @ 4 span: 2 @ 1;
		add: (self lbl: 'Protocol:') at: 1 @ 5; add: inProtocolDrop at: 2 @ 5;
		add: (self lbl: 'Server:') at: 1 @ 6; add: inHostInput at: 2 @ 6;
		add: (self lbl: 'Port:') at: 1 @ 7; add: inPortInput at: 2 @ 7;
		add: (self lbl: 'Security:') at: 1 @ 8; add: inSecurityDrop at: 2 @ 8;
		add: (self lbl: 'Username:') at: 1 @ 9; add: inUserInput at: 2 @ 9;
		add: (self lbl: 'Password:') at: 1 @ 10; add: inPasswordInput at: 2 @ 10;
		add: (self sectionLabel: 'Outgoing mail (SMTP)') at: 1 @ 11 span: 2 @ 1;
		add: (self lbl: 'Server:') at: 1 @ 12; add: outHostInput at: 2 @ 12;
		add: (self lbl: 'Port:') at: 1 @ 13; add: outPortInput at: 2 @ 13;
		add: (self lbl: 'Security:') at: 1 @ 14; add: outSecurityDrop at: 2 @ 14;
		add: (self lbl: 'Username:') at: 1 @ 15; add: outUserInput at: 2 @ 15;
		add: (self lbl: 'Password:') at: 1 @ 16; add: outPasswordInput at: 2 @ 16;
		yourself.
	^ grid""")
g.report()
