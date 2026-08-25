Class {
	#name : 'MailComposer',
	#superclass : 'Object',
	#instVars : [
		'fromAddress',
		'toField',
		'ccField',
		'bccField',
		'subjectField',
		'bodyText'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
MailComposer class >> new [

	^ super new
		  initialize;
		  yourself
]

{ #category : 'as yet unclassified' }
MailComposer class >> replyTo: aMailItem from: fromAddr [

	| c subj |
	c := self new.
	c fromAddress: fromAddr.
	c toField: aMailItem fromField.
	subj := aMailItem subject.
	(subj asLowercase beginsWith: 're:') ifFalse: [ subj := 'Re: ' , subj ].
	c subjectField: subj.
	c bodyText: String cr , String cr , '> ' , (aMailItem bodyText copyReplaceAll: String lf with: String lf , '> ').
	^ c
]

{ #category : 'as yet unclassified' }
MailComposer >> bccField [

	^ bccField
]

{ #category : 'as yet unclassified' }
MailComposer >> bccField: anObject [

	bccField := anObject
]

{ #category : 'as yet unclassified' }
MailComposer >> bodyText [

	^ bodyText
]

{ #category : 'as yet unclassified' }
MailComposer >> bodyText: anObject [

	bodyText := anObject
]

{ #category : 'as yet unclassified' }
MailComposer >> ccField [

	^ ccField
]

{ #category : 'as yet unclassified' }
MailComposer >> ccField: anObject [

	ccField := anObject
]

{ #category : 'as yet unclassified' }
MailComposer >> fromAddress [

	^ fromAddress
]

{ #category : 'as yet unclassified' }
MailComposer >> fromAddress: anObject [

	fromAddress := anObject
]

{ #category : 'as yet unclassified' }
MailComposer >> initialize [

	toField := ''.
	ccField := ''.
	bccField := ''.
	subjectField := ''.
	bodyText := ''
]

{ #category : 'as yet unclassified' }
MailComposer >> message [

	| m |
	m := MailMessage empty.
	fromAddress ifNotNil: [ :f | m setField: 'from' toString: f ].
	m setField: 'to' toString: (toField ifNil: [ '' ]).
	(ccField notNil and: [ ccField notEmpty ]) ifTrue: [ m setField: 'cc' toString: ccField ].
	(bccField notNil and: [ bccField notEmpty ]) ifTrue: [ m setField: 'bcc' toString: bccField ].
	m setField: 'subject' toString: (subjectField ifNil: [ '' ]).
	m setField: 'date' toString: MailMessage dateStampNow.
	m setField: 'content-type' toString: 'text/plain; charset=utf-8'.
	m setField: 'mime-version' toString: '1.0'.
	m body: (MIMEDocument contentType: 'text/plain' content: (bodyText ifNil: [ '' ])).
	^ m
]

{ #category : 'as yet unclassified' }
MailComposer >> subjectField [

	^ subjectField
]

{ #category : 'as yet unclassified' }
MailComposer >> subjectField: anObject [

	subjectField := anObject
]

{ #category : 'as yet unclassified' }
MailComposer >> toField [

	^ toField
]

{ #category : 'as yet unclassified' }
MailComposer >> toField: anObject [

	toField := anObject
]
