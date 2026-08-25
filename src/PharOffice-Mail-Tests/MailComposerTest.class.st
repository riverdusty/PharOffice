Class {
	#name : 'MailComposerTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Mail-Tests',
	#package : 'PharOffice-Mail-Tests'
}

{ #category : 'as yet unclassified' }
MailComposerTest >> testCcIncludedWhenPresent [

	| c |
	c := MailComposer new.
	c
		toField: 'you@there.org';
		ccField: 'cc@there.org';
		subjectField: 'x';
		bodyText: 'y'.
	self assert: (c message hasFieldNamed: 'cc')
]

{ #category : 'as yet unclassified' }
MailComposerTest >> testCcOmittedWhenEmpty [

	| c |
	c := MailComposer new.
	c
		toField: 'you@there.org';
		subjectField: 'x';
		bodyText: 'y'.
	self deny: (c message hasFieldNamed: 'cc')
]

{ #category : 'as yet unclassified' }
MailComposerTest >> testReplyDoesNotDoubleRe [

	| item c |
	item := MailItem fromRawSource: (String crlf join: { 'From: a@b.c'. 'Subject: Re: Hello'. ''. 'hi' }).
	c := MailComposer replyTo: item from: 'me@here.org'.
	self assert: (c subjectField occurrencesOf: $:) equals: 1
]

{ #category : 'as yet unclassified' }
MailComposerTest >> testReplyPrefixesSubject [

	| item c |
	item := MailItem fromRawSource: (String crlf join: { 'From: a@b.c'. 'Subject: Hello'. ''. 'hi' }).
	c := MailComposer replyTo: item from: 'me@here.org'.
	self assert: (c subjectField beginsWith: 'Re:').
	self assert: (c toField includesSubstring: 'a@b.c')
]

{ #category : 'as yet unclassified' }
MailComposerTest >> testRoundTrip [

	| c item |
	c := MailComposer new.
	c
		fromAddress: 'me@here.org';
		toField: 'you@there.org';
		subjectField: 'Meeting';
		bodyText: 'See you at 3.'.
	item := MailItem fromRawSource: c message text.
	self assert: item subject equals: 'Meeting'.
	self assert: (item toField includesSubstring: 'you@there.org').
	self assert: (item bodyText includesSubstring: 'See you at 3.')
]
