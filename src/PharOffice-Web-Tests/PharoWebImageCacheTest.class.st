Class {
	#name : 'PharoWebImageCacheTest',
	#superclass : 'TestCase',
	#category : 'PharOffice-Web-Tests',
	#package : 'PharOffice-Web-Tests'
}

{ #category : 'as yet unclassified' }
PharoWebImageCacheTest >> tearDown [

	PharoWebImageCache reset.
	super tearDown
]

{ #category : 'as yet unclassified' }
PharoWebImageCacheTest >> testNegativeCacheReturnsNil [

	PharoWebImageCache reset.
	PharoWebImageCache at: 'bad' put: PharoWebImageCache missingMarker.
	self assert: (PharoWebImageCache formForUrl: 'bad') isNil
]

{ #category : 'as yet unclassified' }
PharoWebImageCacheTest >> testResetClears [

	PharoWebImageCache at: 'x' put: (Form extent: 2 @ 2 depth: 32).
	PharoWebImageCache reset.
	self assert: PharoWebImageCache size equals: 0
]

{ #category : 'as yet unclassified' }
PharoWebImageCacheTest >> testReturnsCachedForm [

	| f |
	PharoWebImageCache reset.
	f := Form extent: 4 @ 4 depth: 32.
	PharoWebImageCache at: 'u1' put: f.
	self assert: (PharoWebImageCache formForUrl: 'u1') == f
]

{ #category : 'as yet unclassified' }
PharoWebImageCacheTest >> testStoresByUrlKey [

	| f |
	PharoWebImageCache reset.
	f := Form extent: 2 @ 2 depth: 32.
	PharoWebImageCache at: 'http://a/b.png' put: f.
	self assert: (PharoWebImageCache rawAt: 'http://a/b.png') == f.
	self assert: (PharoWebImageCache rawAt: 'http://other') isNil
]
