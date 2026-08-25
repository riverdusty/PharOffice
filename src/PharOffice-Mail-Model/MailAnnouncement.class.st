Class {
	#name : 'MailAnnouncement',
	#superclass : 'Announcement',
	#instVars : [
		'account'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
MailAnnouncement class >> account: anAccount [

	^ self new
		  account: anAccount;
		  yourself
]

{ #category : 'as yet unclassified' }
MailAnnouncement >> account [

	^ account
]

{ #category : 'as yet unclassified' }
MailAnnouncement >> account: anAccount [

	account := anAccount
]
