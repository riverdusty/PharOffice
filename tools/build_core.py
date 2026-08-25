#!/usr/bin/env python3
"""Build PharOffice-Core: shared app base + registry + launcher + World menu."""
from genie import G

g = G()
PKG = "PharOffice-Core"

# =========================================================== PharOfficeApplication
# Shared SpApplication base for every app in the suite.
g.klass("PharOfficeApplication", "SpApplication", PKG)
g.method("PharOfficeApplication", "suiteName\n\t^ 'PharOffice'")
g.method("PharOfficeApplication class", """appName
	"Human-readable name of this app; overridden by subclasses."
	^ 'Application'""")

# =================================================================== PharOfficeApp
# Descriptor for one registered app in the launcher / menu.
g.klass("PharOfficeApp", "Object", PKG,
        ["key", "name", "description", "iconName", "openBlock"])
for slot in ["key", "name", "description", "iconName", "openBlock"]:
    g.method("PharOfficeApp", f"{slot}\n\t^ {slot}")
    g.method("PharOfficeApp", f"{slot}: anObject\n\t{slot} := anObject")
g.method("PharOfficeApp", """open
	^ openBlock value""")
g.method("PharOfficeApp", """printOn: aStream
	aStream nextPutAll: 'PharOfficeApp('; nextPutAll: (name ifNil: [ '?' ]); nextPut: $)""")
g.method("PharOfficeApp class", """key: aSymbol name: aName description: aDesc iconName: anIcon open: aBlock
	^ self new
		key: aSymbol; name: aName; description: aDesc;
		iconName: anIcon; openBlock: aBlock; yourself""")

# ====================================================================== PharOffice
# The suite registry (class-side). Apps register here; the launcher and the
# World menu both read from it.
g.klass("PharOffice", "Object", PKG)
g.evp("PharOffice Apps classVar", "PharOffice addClassVarNamed: #Apps. true")
g.method("PharOffice class", """apps
	Apps ifNil: [ Apps := OrderedCollection new. self registerBuiltInApps ].
	^ Apps""")
g.method("PharOffice class", """register: aPharOfficeApp
	self apps removeAllSuchThat: [ :a | a key = aPharOfficeApp key ].
	self apps add: aPharOfficeApp.
	^ aPharOfficeApp""")
g.method("PharOffice class", """unregister: aKey
	self apps removeAllSuchThat: [ :a | a key = aKey ]""")
g.method("PharOffice class", """appNamed: aKey
	^ self apps detect: [ :a | a key = aKey ] ifNone: [ nil ]""")
g.method("PharOffice class", """reset
	Apps := nil""")
# Auto-discover the suite's apps that happen to be present in the image.
g.method("PharOffice class", """registerBuiltInApps
	(Smalltalk includesKey: #MailApplication) ifTrue: [
		Apps add: (PharOfficeApp
			key: #mail
			name: 'Mail'
			description: 'POP3 / SMTP email client'
			iconName: #mail
			open: [ (Smalltalk at: #MailApplication) open ]) ]""")
g.method("PharOffice class", """openLauncher
	^ PharOfficeLauncher open""")
# World-menu entry — one item per registered app plus the launcher.
g.method("PharOffice class", """menuOn: aBuilder
	<worldMenu>
	(aBuilder item: #PharOffice)
		order: 4.0;
		icon: (self iconNamed: #home);
		with: [
			(aBuilder item: #'Launcher…')
				iconName: #home;
				action: [ self openLauncher ];
				help: 'Open the PharOffice app launcher'.
			aBuilder withSeparatorAfter.
			self apps do: [ :app |
				(aBuilder item: app name)
					iconName: app iconName;
					action: [ app open ];
					help: app description ] ]""")
g.method("PharOffice class", """iconNamed: aSymbol
	^ Smalltalk ui icons iconNamed: aSymbol""")

g.report()
