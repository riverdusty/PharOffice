Class {
	#name : 'MailFolderChanged',
	#superclass : 'MailAnnouncement',
	#instVars : [
		'folder'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
MailFolderChanged class >> account: anAccount folder: aFolder [

	^ self new
		  account: anAccount;
		  folder: aFolder;
		  yourself
]

{ #category : 'as yet unclassified' }
MailFolderChanged >> folder [

	^ folder
]

{ #category : 'as yet unclassified' }
MailFolderChanged >> folder: aFolder [

	folder := aFolder
]
