Class {
	#name : 'MailStore',
	#superclass : 'Object',
	#instVars : [
		'accounts'
	],
	#classVars : [
		'Default'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
MailStore class >> accountsKey [

	^ #mailAccounts
]

{ #category : 'as yet unclassified' }
MailStore class >> database [

	^ PharOfficeStorage core
]

{ #category : 'as yet unclassified' }
MailStore class >> default [

	^ Default ifNil: [ Default := self load ]
]

{ #category : 'as yet unclassified' }
MailStore class >> filePath [

	^ Smalltalk imageDirectory / 'pharoffice-mail-accounts.ston'
]

{ #category : 'as yet unclassified' }
MailStore class >> load [

	| store loaded |
	store := self new.
	loaded := false.
	[
		store accounts addAll: (self database at: self accountsKey ifAbsent: [ #(  ) ]).
		loaded := true ]
		on: Error
		do: [ :e |  ].
	(loaded not or: [ store accounts isEmpty ]) ifTrue: [ "fall back to the legacy STON snapshot if the object DB is unreadable"
			| path |
			path := Smalltalk imageDirectory / 'pharoffice-mail-accounts.ston'.
			path exists ifTrue: [
					[ (path readStreamDo: [ :s | STON fromStream: s ]) do: [ :d | store accounts add: (MailAccount fromStonDictionary: d) ] ]
						on: Error
						do: [ :e |  ] ] ].
	^ store
]

{ #category : 'as yet unclassified' }
MailStore class >> migrateFromStonIfPresent [

	| path dicts store |
	path := Smalltalk imageDirectory / 'pharoffice-mail-accounts.ston'.
	path exists ifFalse: [ ^ 0 ].
	(self database at: self accountsKey ifAbsent: [ nil ]) ifNotNil: [ ^ 0 ].
	dicts := [ path readStreamDo: [ :s | STON fromStream: s ] ]
		         on: Error
		         do: [ :e | ^ 0 ].
	store := self new.
	dicts do: [ :d | store accounts add: (MailAccount fromStonDictionary: d) ].
	store save.
	^ store accounts size
]

{ #category : 'as yet unclassified' }
MailStore class >> reset [

	Default := nil
]

{ #category : 'as yet unclassified' }
MailStore >> accounts [

	^ accounts
]

{ #category : 'as yet unclassified' }
MailStore >> addAccount: anAccount [

	accounts add: anAccount.
	self save.
	^ anAccount
]

{ #category : 'as yet unclassified' }
MailStore >> initialize [

	super initialize.
	accounts := OrderedCollection new
]

{ #category : 'as yet unclassified' }
MailStore >> removeAccount: anAccount [

	accounts remove: anAccount ifAbsent: [ ].
	self save
]

{ #category : 'as yet unclassified' }
MailStore >> save [

	self class database at: self class accountsKey put: accounts
]
