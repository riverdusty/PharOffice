Class {
	#name : 'PharOffice',
	#superclass : 'Object',
	#classVars : [
		'Apps'
	],
	#category : 'PharOffice-Core',
	#package : 'PharOffice-Core'
}

{ #category : 'as yet unclassified' }
PharOffice class >> appNamed: aKey [

	^ self apps detect: [ :a | a key = aKey ] ifNone: [ nil ]
]

{ #category : 'as yet unclassified' }
PharOffice class >> apps [

	Apps ifNil: [
			Apps := OrderedCollection new.
			self registerBuiltInApps ].
	^ Apps
]

{ #category : 'as yet unclassified' }
PharOffice class >> iconNamed: aSymbol [

	^ Smalltalk ui icons iconNamed: aSymbol
]

{ #category : 'as yet unclassified' }
PharOffice class >> menuOn: aBuilder [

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
							help: app description ] ]
]

{ #category : 'as yet unclassified' }
PharOffice class >> openLauncher [

	^ PharOfficeLauncher open
]

{ #category : 'as yet unclassified' }
PharOffice class >> register: aPharOfficeApp [

	self apps removeAllSuchThat: [ :a | a key = aPharOfficeApp key ].
	self apps add: aPharOfficeApp.
	^ aPharOfficeApp
]

{ #category : 'as yet unclassified' }
PharOffice class >> registerBuiltInApps [

	(Smalltalk includesKey: #MailApplication) ifTrue: [
			Apps add: (PharOfficeApp
					 key: #mail
					 name: 'Mail'
					 description: 'POP3 / SMTP email client'
					 iconName: #mail
					 open: [ (Smalltalk at: #MailApplication) open ]) ].
	(Smalltalk includesKey: #WriterApplication) ifTrue: [
			Apps add: (PharOfficeApp
					 key: #writer
					 name: 'Writer'
					 description: 'Rich text editor'
					 iconName: #edit
					 open: [ (Smalltalk at: #WriterApplication) open ]) ]
]

{ #category : 'as yet unclassified' }
PharOffice class >> reset [

	Apps := nil
]

{ #category : 'as yet unclassified' }
PharOffice class >> unregister: aKey [

	self apps removeAllSuchThat: [ :a | a key = aKey ]
]
