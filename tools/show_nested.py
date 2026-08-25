from genie import G
g = G()
code = r"""[ | app acc client raw |
(Smalltalk at: #DemoClient ifAbsent: [nil]) ifNotNil: [:c | [c window close] on: Error do: [:e|]].
app := MailApplication new.
acc := MailAccount new.
acc name: 'Inspired (IMAP)'; email: 'gareth@inspired.org'; incomingProtocol: #imap;
	incomingHost: 'mail.inspired.org'; incomingPort: 993; incomingSecurity: #ssl.
app store accounts addFirst: acc.
acc rebuildFolderTreeFrom: {
	IMAPMailbox name: 'INBOX' delimiter: '.' flags: #().
	IMAPMailbox name: 'INBOX.Work' delimiter: '.' flags: #().
	IMAPMailbox name: 'INBOX.Work.Clients' delimiter: '.' flags: #().
	IMAPMailbox name: 'INBOX.Work.2026' delimiter: '.' flags: #().
	IMAPMailbox name: 'INBOX.Personal' delimiter: '.' flags: #().
	IMAPMailbox name: 'Archive' delimiter: '.' flags: #().
	IMAPMailbox name: 'Archive.2025' delimiter: '.' flags: #().
	IMAPMailbox name: 'Sent' delimiter: '.' flags: #().
	IMAPMailbox name: 'Trash' delimiter: '.' flags: #() }.
raw := String crlf join: { 'From: Alice <alice@example.com>'. 'Subject: Client proposal'. 'Date: Tue, 28 Jul 2026 09:00:00 +0000'. ''. 'Draft attached.' }.
(acc folderAtPath: 'INBOX.Work.Clients') addItem: (MailItem fromRawSource: raw).
client := app newPresenter: MailClientPresenter.
Smalltalk at: #DemoClient put: client.
client open.
(client instVarNamed: 'accountTree') expandAll.
'opened' ] on: Error do: [:e | e class name, ' -> ', (e messageText ifNil: ['(nil)'])]"""
print("open:", g.ev(code))
import time; time.sleep(1.3)
print(g.ev("PNGReadWriter putForm: Smalltalk currentWorld imageForm onFileNamed: 'C:/Users/Admin/Documents/Claude/PharOffice/tools/shot_nested.png'. 'ok'"))
