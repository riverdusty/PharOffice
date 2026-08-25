#!/usr/bin/env python3
"""cid: inline image support — extract Content-ID image parts from the email and
resolve <img src='cid:...'> against them. Decoding runs in the render background."""
from genie import G

g = G()

# --- MailItem: build a cid -> Form map from the email's MIME parts -----------
g.klass("MailItem", "Object", "PharOffice-Mail-Model",
        ["uid", "subject", "fromField", "toField", "date", "seen", "flagged",
         "size", "rawSource", "message", "folder", "inlineImages"])

g.method("MailItem", """inlineImageForms
	"Answer a Dictionary of content-id -> Form for the email's inline images."
	^ inlineImages ifNil: [ inlineImages := self extractInlineImages ]""")
g.method("MailItem", """extractInlineImages
	| map |
	map := Dictionary new.
	(self contentTypeString includesSubstring: 'multipart') ifTrue: [
		self collectInlineImagesFrom: (self rawSource ifNil: [ '' ])
			boundary: ([ self message attachmentSeparator ] on: Error do: [ :e | nil ])
			into: map ].
	^ map""")
g.method("MailItem", """collectInlineImagesFrom: aRaw boundary: aBoundary into: map
	(aBoundary isNil or: [ aBoundary isEmpty ]) ifTrue: [ ^ self ].
	(self splitString: aRaw on: '--' , aBoundary) do: [ :segment |
		| headers ct |
		headers := self headersOf: segment.
		ct := (self headerValueIn: headers named: 'content-type') asLowercase.
		(ct includesSubstring: 'multipart') ifTrue: [
			self collectInlineImagesFrom: (self bodyOf: segment) boundary: (self boundaryOf: ct) into: map ].
		(ct beginsWith: 'image/') ifTrue: [
			| cid |
			cid := self stripAngleBrackets: (self headerValueIn: headers named: 'content-id').
			cid notEmpty ifTrue: [
				| form |
				form := self imageFormFrom: (self bodyOf: segment)
					transferEncoding: (self headerValueIn: headers named: 'content-transfer-encoding').
				form ifNotNil: [ map at: cid put: form ] ] ] ]""")
g.method("MailItem", """stripAngleBrackets: aString
	| t |
	t := aString trimBoth.
	(t beginsWith: '<') ifTrue: [ t := t allButFirst ].
	(t endsWith: '>') ifTrue: [ t := t allButLast ].
	^ t trimBoth""")
g.method("MailItem", """imageFormFrom: body transferEncoding: te
	| bytes |
	bytes := (te notNil and: [ te asLowercase trimBoth = 'base64' ])
		ifTrue: [ [ body base64Decoded ] on: Error do: [ :e | nil ] ]
		ifFalse: [ body asByteArray ].
	bytes ifNil: [ ^ nil ].
	^ [ ImageReadWriter formFromStream: bytes readStream ] on: Error do: [ :e | nil ]""")

# --- renderer: resolve cid: against a supplied map --------------------------
g.klass("PharoHtmlTextRenderer", "Object", "PharOffice-Web",
        ["stream", "linkHandler", "orderedCounters", "loadImages", "cidImages"])
g.method("PharoHtmlTextRenderer", "cidImages: aDict\n\tcidImages := aDict")
g.method("PharoHtmlTextRenderer class", """render: aHtmlString onLink: aBlock loadImages: aFlag cids: aDict
	^ self new linkHandler: aBlock; loadImages: aFlag; cidImages: aDict; render: aHtmlString""")
g.method("PharoHtmlTextRenderer", """fetchImageForm: src
	(src beginsWith: 'cid:') ifTrue: [ ^ self resolveCid: (src allButFirst: 4) ].
	(src beginsWith: 'data:') ifTrue: [ ^ self decodeDataUri: src ].
	((src beginsWith: 'http:') or: [ src beginsWith: 'https:' ]) ifTrue: [
		^ [ ImageReadWriter formFromStream:
			(ZnClient new beOneShot; url: src; get) readStream ]
		on: Error do: [ :e | nil ] ].
	^ nil""")
g.method("PharoHtmlTextRenderer", """resolveCid: anId
	| key |
	cidImages ifNil: [ ^ nil ].
	key := anId trimBoth.
	^ cidImages at: key ifAbsent: [
		"tolerate a domain suffix mismatch: cid:foo@host vs Content-ID: foo"
		cidImages at: (key copyUpTo: $@) ifAbsent: [
			cidImages keys detect: [ :k | (k copyUpTo: $@) = (key copyUpTo: $@) ]
				ifFound: [ :k | cidImages at: k ] ifNone: [ nil ] ] ]""")

# --- PharoWebPresenter: accept an inline-images block, resolved in background -
g.klass("PharoWebPresenter", "SpPresenter", "PharOffice-Web",
        ["textPresenter", "linkHandler", "currentHtml", "inlineImagesBlock"])
g.method("PharoWebPresenter", """renderHtml: aHtmlString inlineImages: aBlock
	inlineImagesBlock := aBlock.
	self renderHtml: aHtmlString""")
g.method("PharoWebPresenter", """renderHtml: aHtmlString
	currentHtml := aHtmlString.
	textPresenter text: (PharoHtmlTextRenderer render: aHtmlString onLink: [ :u | self openLink: u ] loadImages: false cids: nil).
	self loadImagesFor: aHtmlString""")
g.method("PharoWebPresenter", """loadImagesFor: aHtmlString
	(aHtmlString isNil or: [ (aHtmlString includesSubstring: '<img') not ]) ifTrue: [ ^ self ].
	[ | cids full |
	  cids := [ inlineImagesBlock ifNil: [ Dictionary new ] ifNotNil: [ inlineImagesBlock value ] ]
		on: Error do: [ :e | Dictionary new ].
	  full := PharoHtmlTextRenderer render: aHtmlString onLink: [ :u | self openLink: u ] loadImages: true cids: cids.
	  UIManager default defer: [
		currentHtml == aHtmlString ifTrue: [ textPresenter text: full ] ] ]
		forkAt: Processor userBackgroundPriority named: 'html images'""")

# --- mail client: pass the item's inline images -----------------------------
g.method("MailClientPresenter", """messageSelectionChanged: item
	currentItem := item.
	item ifNil: [ bodyView renderHtml: ''. ^ self refreshButtons ].
	item seen ifFalse: [
		item seen: true.
		accountTree refresh ].
	bodyView renderHtml: (self htmlForItem: item) inlineImages: [ item inlineImageForms ].
	self refreshButtons""")

g.report()
