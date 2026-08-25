#!/usr/bin/env python3
"""Make error messages informative: always include the exception class name."""
from genie import G

g = G()

g.method("MailAccount", """describeError: anError
	| msg |
	msg := [ anError messageText ] on: Error do: [ :e | nil ].
	(msg isNil or: [ msg isEmpty ])
		ifTrue: [ ^ anError class name ]
		ifFalse: [ ^ anError class name , ': ' , msg ]""")

g.method("MailAccount", """refresh
	[ [ self announceStatus: 'Fetching mail…' busy: true.
	   self backend fetchInto: self inbox.
	   self announce: (MailFolderChanged account: self folder: self inbox).
	   self announceStatus: 'Idle' busy: false ]
	  on: Error
	  do: [ :e | self announceStatus: 'Error — ' , (self describeError: e) busy: false ] ]
		forkAt: Processor userBackgroundPriority named: 'mail refresh ' , self displayName""")

g.method("MailAccount", """sendMessage: aMailMessage onSuccess: aBlock onError: errBlock
	[ [ self announceStatus: 'Sending…' busy: true.
	   self sender send: aMailMessage.
	   self announceStatus: 'Sent' busy: false.
	   UIManager default defer: aBlock ]
	  on: Error
	  do: [ :e | self announceStatus: 'Send failed — ' , (self describeError: e) busy: false.
	           UIManager default defer: [ errBlock value: e ] ] ]
		forkAt: Processor userBackgroundPriority named: 'mail send ' , self displayName""")

g.method("MailAccount", """deleteItem: aMailItem
	[ [ self backend deleteItem: aMailItem.
	   aMailItem folder removeItem: aMailItem.
	   self announce: (MailFolderChanged account: self folder: aMailItem folder) ]
	  on: Error
	  do: [ :e | self announceStatus: 'Delete failed — ' , (self describeError: e) busy: false ] ]
		forkAt: Processor userBackgroundPriority named: 'mail delete'""")

g.report()
