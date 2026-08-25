Class {
	#name : 'MailApplication',
	#superclass : 'PharOfficeApplication',
	#instVars : [
		'store'
	],
	#category : 'PharOffice-Mail-UI',
	#package : 'PharOffice-Mail-UI'
}

{ #category : 'as yet unclassified' }
MailApplication class >> appName [

	^ 'Mail'
]

{ #category : 'as yet unclassified' }
MailApplication class >> open [

	^ self new run
]

{ #category : 'as yet unclassified' }
MailApplication >> run [

	self start
]

{ #category : 'as yet unclassified' }
MailApplication >> start [

	(self instantiate: MailClientPresenter) open
]

{ #category : 'as yet unclassified' }
MailApplication >> store [

	^ store ifNil: [ store := MailStore default ]
]

{ #category : 'as yet unclassified' }
MailApplication >> store: aStore [

	store := aStore
]
