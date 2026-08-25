from genie import G
g = G()
code = r"""[ | app acc client raw |
(Smalltalk at: #DemoClient ifAbsent: [nil]) ifNotNil: [:c | [c window close] on: Error do: [:e|]].
MailStore reset. PharOfficeStorage reset.
app := MailApplication new.
acc := MailAccount new.
acc name: 'Demo IMAP'; email: 'demo@x.org'; incomingProtocol: #imap.
app store accounts addFirst: acc.
acc rebuildFolderTreeFrom: {
	IMAPMailbox name: 'INBOX' delimiter: '.' flags: #().
	IMAPMailbox name: 'INBOX.Work' delimiter: '.' flags: #().
	IMAPMailbox name: 'INBOX.Work.2026' delimiter: '.' flags: #().
	IMAPMailbox name: 'Archive' delimiter: '.' flags: #() }.
client := app newPresenter: MailClientPresenter.
Smalltalk at: #DemoClient put: client.
client open.
(client instVarNamed: 'accountTree') expandAll.
raw := String crlf join: { 'From: Bob <b@x.org>'. 'Subject: New msg'. ''. 'hi' }.
(acc folderAtPath: 'INBOX.Work') addItem: (MailItem fromRawSource: raw).
"simulate a folder-contents-changed announcement (what a fetch triggers)"
client onFolderChanged: (MailFolderChanged account: acc folder: (acc folderAtPath: 'INBOX.Work')).
'done' ] on: Error do: [:e | e class name, ' -> ', (e messageText ifNil: ['(nil)'])]"""
print("open:", g.ev(code))
import time; time.sleep(1.3)
print(g.ev("PNGReadWriter putForm: Smalltalk currentWorld imageForm onFileNamed: 'C:/Users/Admin/Documents/Claude/PharOffice/tools/shot_refresh.png'. 'ok'"))
