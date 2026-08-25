#!/usr/bin/env python3
"""Suite baseline + Core tests; retire the Mail-only baseline."""
from genie import G

g = G()

# --------------------------------------------------------- Core tests
TP = "PharOffice-Core-Tests"
g.klass("PharOfficeRegistryTest", "TestCase", TP)
g.method("PharOfficeRegistryTest", """testMailIsDiscovered
	PharOffice reset.
	self assert: (PharOffice appNamed: #mail) notNil.
	self assert: (PharOffice appNamed: #mail) name equals: 'Mail'""")
g.method("PharOfficeRegistryTest", """testRegisterReplacesByKey
	| before |
	PharOffice reset.
	before := PharOffice apps size.
	PharOffice register: (PharOfficeApp key: #mail name: 'Mail X' description: 'x' iconName: #mail open: [ nil ]).
	self assert: PharOffice apps size equals: before.
	self assert: (PharOffice appNamed: #mail) name equals: 'Mail X'.
	PharOffice reset""")
g.method("PharOfficeRegistryTest", """testRegisterAndUnregister
	PharOffice reset.
	PharOffice register: (PharOfficeApp key: #demo name: 'Demo' description: 'd' iconName: #page open: [ nil ]).
	self assert: (PharOffice appNamed: #demo) notNil.
	PharOffice unregister: #demo.
	self assert: (PharOffice appNamed: #demo) isNil.
	PharOffice reset""")
g.method("PharOfficeRegistryTest", """testAppOpenBlockRuns
	| ran app |
	ran := false.
	app := PharOfficeApp key: #t name: 'T' description: 'd' iconName: #page open: [ ran := true ].
	app open.
	self assert: ran""")

# --------------------------------------------------------- suite baseline
BP = "BaselineOfPharOffice"
g.klass("BaselineOfPharOffice", "BaselineOf", BP)
g.method("BaselineOfPharOffice", """baseline: spec
	<baseline>
	spec for: #common do: [
		spec package: 'PharOffice-Core'.
		spec package: 'PharOffice-Mail-Model'.
		spec package: 'PharOffice-Mail-UI'
			with: [ spec requires: #('PharOffice-Core' 'PharOffice-Mail-Model') ].
		spec package: 'PharOffice-Mail-Tests'
			with: [ spec requires: #('PharOffice-Mail-Model') ].
		spec package: 'PharOffice-Core-Tests'
			with: [ spec requires: #('PharOffice-Core' 'PharOffice-Mail-UI') ].
		spec group: 'Core' with: #('PharOffice-Core').
		spec group: 'Mail' with: #('PharOffice-Core' 'PharOffice-Mail-Model' 'PharOffice-Mail-UI').
		spec group: 'Tests' with: #('PharOffice-Core-Tests' 'PharOffice-Mail-Tests').
		spec group: 'default' with: #('Mail' 'Tests') ]""")

g.report()
