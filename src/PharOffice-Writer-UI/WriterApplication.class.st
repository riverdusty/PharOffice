Class {
	#name : 'WriterApplication',
	#superclass : 'PharOfficeApplication',
	#instVars : [
		'store'
	],
	#category : 'PharOffice-Writer-UI',
	#package : 'PharOffice-Writer-UI'
}

{ #category : 'as yet unclassified' }
WriterApplication class >> appName [

	^ 'Writer'
]

{ #category : 'as yet unclassified' }
WriterApplication class >> open [

	^ self new run
]

{ #category : 'as yet unclassified' }
WriterApplication >> run [

	self start
]

{ #category : 'as yet unclassified' }
WriterApplication >> start [

	(self instantiate: WriterPresenter) open
]

{ #category : 'as yet unclassified' }
WriterApplication >> store [

	^ store ifNil: [ store := WriterStore default ]
]

{ #category : 'as yet unclassified' }
WriterApplication >> store: aStore [

	store := aStore
]
