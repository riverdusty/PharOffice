Class {
	#name : 'PharOfficeLauncher',
	#superclass : 'SpPresenter',
	#instVars : [
		'titleLabel',
		'appList',
		'buttonBox'
	],
	#category : 'PharOffice-Core',
	#package : 'PharOffice-Core'
}

{ #category : 'as yet unclassified' }
PharOfficeLauncher class >> defaultTitleStyle [

	^ 'PharOffice launcher'
]

{ #category : 'as yet unclassified' }
PharOfficeLauncher class >> open [

	^ self new open
]

{ #category : 'as yet unclassified' }
PharOfficeLauncher >> connectPresenters [

	appList whenActivatedDo: [ :selection | self openApp: selection selectedItem ].
	buttonBox action: [ self openApp: appList selectedItem ]
]

{ #category : 'as yet unclassified' }
PharOfficeLauncher >> defaultLayout [

	^ SpBoxLayout newTopToBottom
		  spacing: 6;
		  add: titleLabel expand: false;
		  add: (self newLabel label: 'Choose an app to open:') expand: false;
		  add: appList;
		  add: (SpBoxLayout newLeftToRight
				   addLast: buttonBox expand: false;
				   yourself)
		  expand: false;
		  yourself
]

{ #category : 'as yet unclassified' }
PharOfficeLauncher >> initializePresenters [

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
		             yourself
]

{ #category : 'as yet unclassified' }
PharOfficeLauncher >> initializeWindow: aWindow [

	aWindow
		title: 'PharOffice Launcher';
		initialExtent: 420 @ 340
]

{ #category : 'as yet unclassified' }
PharOfficeLauncher >> openApp: anApp [

	anApp ifNil: [ ^ self ].
	anApp open
]
