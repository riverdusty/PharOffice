#!/usr/bin/env python3
"""PharOfficeLauncher — a window of app tiles."""
from genie import G

g = G()
PKG = "PharOffice-Core"

g.klass("PharOfficeLauncher", "SpPresenter", PKG, ["titleLabel", "appList", "buttonBox"])

g.method("PharOfficeLauncher", """initializePresenters
	titleLabel := self newLabel label: 'PharOffice'.
	titleLabel addStyle: 'title'.
	appList := self newList.
	appList
		items: PharOffice apps;
		display: [ :app | app name , '  —  ' , (app description ifNil: [ '' ]) ];
		displayIcon: [ :app | self iconNamed: app iconName ];
		activateOnDoubleClick.
	buttonBox := self newButton
		label: 'Open';
		icon: (self iconNamed: #smallForward);
		yourself""")

g.method("PharOfficeLauncher", """defaultLayout
	^ SpBoxLayout newTopToBottom
		spacing: 6;
		add: titleLabel expand: false;
		add: (self newLabel label: 'Choose an app to open:') expand: false;
		add: appList;
		add: (SpBoxLayout newLeftToRight
			addLast: buttonBox expand: false;
			yourself) expand: false;
		yourself""")

g.method("PharOfficeLauncher", """connectPresenters
	appList whenActivatedDo: [ :selection | self openApp: selection selectedItem ].
	buttonBox action: [ self openApp: appList selectedItem ]""")

g.method("PharOfficeLauncher", """initializeWindow: aWindow
	aWindow
		title: 'PharOffice Launcher';
		initialExtent: 420 @ 340""")

g.method("PharOfficeLauncher", """openApp: anApp
	anApp ifNil: [ ^ self ].
	anApp open""")

# a little styling so the title stands out
g.method("PharOfficeLauncher class", """defaultTitleStyle
	^ 'PharOffice launcher'""")

g.report()
