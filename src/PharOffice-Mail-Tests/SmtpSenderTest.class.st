Class {
	#name : 'SmtpSenderTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Mail-Tests',
	#package : 'PharOffice-Mail-Tests'
}

{ #category : 'as yet unclassified' }
SmtpSenderTest >> testAddressesInEmpty [

	self assert: ((SmtpSender on: nil) addressesIn: '') isEmpty
]

{ #category : 'as yet unclassified' }
SmtpSenderTest >> testAddressesInMultiple [

	| s addrs |
	s := SmtpSender on: nil.
	addrs := s addressesIn: 'bob@example.com, carol@example.com'.
	self assert: addrs size equals: 2
]

{ #category : 'as yet unclassified' }
SmtpSenderTest >> testAddressesInSingle [

	| s addrs |
	s := SmtpSender on: nil.
	addrs := s addressesIn: 'bob@example.com'.
	self assert: (addrs anySatisfy: [ :a | a includesSubstring: 'bob@example.com' ])
]
