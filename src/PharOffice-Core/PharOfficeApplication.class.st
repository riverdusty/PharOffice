Class {
	#name : 'PharOfficeApplication',
	#superclass : 'SpApplication',
	#category : 'PharOffice-Core',
	#package : 'PharOffice-Core'
}

{ #category : 'as yet unclassified' }
PharOfficeApplication class >> appName [
	"Human-readable name of this app; overridden by subclasses."

	^ 'Application'
]

{ #category : 'as yet unclassified' }
PharOfficeApplication >> suiteName [

	^ 'PharOffice'
]
