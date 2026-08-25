Class {
	#name : 'PharOfficeApp',
	#superclass : 'Object',
	#instVars : [
		'key',
		'name',
		'description',
		'iconName',
		'openBlock'
	],
	#category : 'PharOffice-Core',
	#package : 'PharOffice-Core'
}

{ #category : 'as yet unclassified' }
PharOfficeApp class >> key: aSymbol name: aName description: aDesc iconName: anIcon open: aBlock [

	^ self new
		  key: aSymbol;
		  name: aName;
		  description: aDesc;
		  iconName: anIcon;
		  openBlock: aBlock;
		  yourself
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> description [

	^ description
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> description: anObject [

	description := anObject
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> iconName [

	^ iconName
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> iconName: anObject [

	iconName := anObject
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> key [

	^ key
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> key: anObject [

	key := anObject
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> name [

	^ name
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> name: anObject [

	name := anObject
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> open [

	^ openBlock value
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> openBlock [

	^ openBlock
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> openBlock: anObject [

	openBlock := anObject
]

{ #category : 'as yet unclassified' }
PharOfficeApp >> printOn: aStream [

	aStream
		nextPutAll: 'PharOfficeApp(';
		nextPutAll: (name ifNil: [ '?' ]);
		nextPut: $)
]
