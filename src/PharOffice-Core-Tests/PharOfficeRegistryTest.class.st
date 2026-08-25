Class {
	#name : 'PharOfficeRegistryTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Core-Tests',
	#package : 'PharOffice-Core-Tests'
}

{ #category : 'as yet unclassified' }
PharOfficeRegistryTest >> testAppOpenBlockRuns [

	| ran app |
	ran := false.
	app := PharOfficeApp
		       key: #t
		       name: 'T'
		       description: 'd'
		       iconName: #page
		       open: [ ran := true ].
	app open.
	self assert: ran
]

{ #category : 'as yet unclassified' }
PharOfficeRegistryTest >> testMailIsDiscovered [

	PharOffice reset.
	self assert: (PharOffice appNamed: #mail) notNil.
	self assert: (PharOffice appNamed: #mail) name equals: 'Mail'
]

{ #category : 'as yet unclassified' }
PharOfficeRegistryTest >> testRegisterAndUnregister [

	PharOffice reset.
	PharOffice register: (PharOfficeApp
			 key: #demo
			 name: 'Demo'
			 description: 'd'
			 iconName: #page
			 open: [ nil ]).
	self assert: (PharOffice appNamed: #demo) notNil.
	PharOffice unregister: #demo.
	self assert: (PharOffice appNamed: #demo) isNil.
	PharOffice reset
]

{ #category : 'as yet unclassified' }
PharOfficeRegistryTest >> testRegisterReplacesByKey [

	| before |
	PharOffice reset.
	before := PharOffice apps size.
	PharOffice register: (PharOfficeApp
			 key: #mail
			 name: 'Mail X'
			 description: 'x'
			 iconName: #mail
			 open: [ nil ]).
	self assert: PharOffice apps size equals: before.
	self assert: (PharOffice appNamed: #mail) name equals: 'Mail X'.
	PharOffice reset
]
