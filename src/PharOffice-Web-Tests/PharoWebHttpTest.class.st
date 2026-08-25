Class {
	#name : 'PharoWebHttpTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Web-Tests',
	#package : 'PharOffice-Web-Tests'
}

{ #category : 'as yet unclassified' }
PharoWebHttpTest >> testParseExplicitPort [

	self assert: ((PharoWebHttp parseUrl: 'https://h.com:8443/x') at: 3) equals: 8443
]

{ #category : 'as yet unclassified' }
PharoWebHttpTest >> testParseHttpDefaultPort [

	self assert: ((PharoWebHttp parseUrl: 'http://h.com/x') at: 3) equals: 80
]

{ #category : 'as yet unclassified' }
PharoWebHttpTest >> testParseHttpsWithPath [

	| p |
	p := PharoWebHttp parseUrl: 'https://host.example.com/a/b.png?x=1'.
	self assert: (p at: 1) equals: 'https'.
	self assert: (p at: 2) equals: 'host.example.com'.
	self assert: (p at: 3) equals: 443.
	self assert: (p at: 4) equals: '/a/b.png?x=1'
]

{ #category : 'as yet unclassified' }
PharoWebHttpTest >> testParseInvalidIsNil [

	self assert: (PharoWebHttp parseUrl: 'not a url') isNil
]

{ #category : 'as yet unclassified' }
PharoWebHttpTest >> testParseNoPathGivesSlash [

	self assert: ((PharoWebHttp parseUrl: 'https://h.com') at: 4) equals: '/'
]

{ #category : 'as yet unclassified' }
PharoWebHttpTest >> testResolveAbsoluteLocation [

	self assert: (PharoWebHttp resolve: 'https://other/x' against: 'h.com' scheme: 'https') equals: 'https://other/x'
]

{ #category : 'as yet unclassified' }
PharoWebHttpTest >> testResolveRelativeLocation [

	self assert: (PharoWebHttp resolve: '/y/z' against: 'h.com' scheme: 'https') equals: 'https://h.com/y/z'
]
