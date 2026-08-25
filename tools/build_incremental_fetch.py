#!/usr/bin/env python3
"""Incremental IMAP fetch: on every folder click, SELECT and download only
messages whose UID we don't already have. Clicking always checks for new."""
from genie import G

g = G()

# Incremental fetch: keep existing items, add only messages with new UIDs.
g.method("ImapBackend", """fetchInto: aFolder
	| client count existingUids results |
	client := self openClient.
	[ count := client select: (self imapNameFor: aFolder).
	  count > 0 ifTrue: [
		existingUids := (aFolder items collect: [ :i | i uid ]) asSet.
		aFolder items isEmpty
			ifTrue: [
				"first load — most recent page by sequence number"
				| lo |
				lo := (count - self fetchLimit + 1) max: 1.
				results := client fetch: (lo printString , ':' , count printString)
					items: '(UID FLAGS BODY.PEEK[])' ]
			ifFalse: [
				"incremental — only UIDs above the highest we already hold"
				| maxUid |
				maxUid := (aFolder items collect: [ :i | i uid ifNil: [ 0 ] ]) max.
				results := client uidFetch: ((maxUid + 1) printString , ':*')
					items: '(UID FLAGS BODY.PEEK[])' ].
		results do: [ :fr |
			(fr uid notNil and: [ (existingUids includes: fr uid) not ]) ifTrue: [
				| item |
				item := MailItem fromRawSource: (fr rawData ifNil: [ '' ]).
				item uid: fr uid.
				item seen: fr isSeen.
				aFolder addItem: item ] ] ] ]
	ensure: [ [ client logout. client close ] on: Error do: [ :e | ] ].
	^ aFolder items""")

# Clicking a folder ALWAYS checks the server (incremental), showing cache first.
g.method("MailClientPresenter", """autoFetchCurrentFolder
	(currentFolder notNil and: [ currentFolder account notNil ]) ifTrue: [
		currentFolder account fetchFolder: currentFolder ]""")

g.report()
