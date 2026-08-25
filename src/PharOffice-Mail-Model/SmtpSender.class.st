Class {
	#name : 'SmtpSender',
	#superclass : 'Object',
	#instVars : [
		'account'
	],
	#category : 'PharOffice-Mail-Model',
	#package : 'PharOffice-Mail-Model'
}

{ #category : 'as yet unclassified' }
SmtpSender class >> on: anAccount [

	^ self new
		  account: anAccount;
		  yourself
]

{ #category : 'as yet unclassified' }
SmtpSender >> account [

	^ account
]

{ #category : 'as yet unclassified' }
SmtpSender >> account: anAccount [

	account := anAccount
]

{ #category : 'as yet unclassified' }
SmtpSender >> addressesIn: aString [

	(aString isNil or: [ aString isEmpty ]) ifTrue: [ ^ #(  ) ].
	^ [ MailAddressParser addressesIn: aString ]
		  on: Error
		  do: [ :e | (aString substrings: ',;') collect: [ :s | s trimBoth ] ]
]

{ #category : 'as yet unclassified' }
SmtpSender >> openSecureClient [

	| client addr |
	client := PharoMailSecureSmtpClient new.
	client sniHost: account outgoingHost.
	account outgoingSecurity = #starttls
		ifTrue: [ client useStartTLS ]
		ifFalse: [ client useSSL ].
	addr := NetNameResolver addressForName: account outgoingHost timeout: 30.
	(addr isNil or: [ addr = SocketAddress zero ]) ifTrue: [ ^ self error: 'Cannot resolve ' , account outgoingHost ].
	client openOnHost: addr port: account outgoingPort.
	^ client
]

{ #category : 'as yet unclassified' }
SmtpSender >> send: aMailMessage [

	| recips |
	recips := OrderedCollection new.
	recips addAll: (self addressesIn: aMailMessage to).
	recips addAll: (self addressesIn: aMailMessage cc).
	recips addAll: (self addressesIn: aMailMessage bcc).
	^ self sendText: aMailMessage text from: account email to: recips
]

{ #category : 'as yet unclassified' }
SmtpSender >> sendText: messageText from: fromAddr to: recipients [

	| client secure |
	secure := account outgoingSecurity.
	client := secure = #none
		          ifTrue: [ SMTPClient openOnHostNamed: account outgoingHost port: account outgoingPort ]
		          ifFalse: [ self openSecureClient ].
	[
		account outgoingUser ifNotNil: [ :u |
				client user: u.
				client password: account outgoingPassword ].
		client login.
		client mailFrom: fromAddr to: recipients asArray text: messageText.
		client quit ] ensure: [
			[ client close ]
				on: Error
				do: [ :e |  ] ]
]
