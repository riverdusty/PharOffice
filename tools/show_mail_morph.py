from genie import G
import time
g = G()
code = r"""[ | app acc inbox client raw |
(Smalltalk at: #DemoClient ifAbsent: [nil]) ifNotNil: [:c | [c window close] on: Error do: [:e|]].
MailStore reset. PharOfficeStorage reset.
app := MailApplication new.
acc := MailAccount new.
acc name: 'HTML Demo'; email: 'demo@x.org'; incomingProtocol: #pop3.
app store accounts addFirst: acc.
inbox := acc inbox.
raw := String crlf join: {
  'From: Newsletter <news@example.com>'. 'To: demo@x.org'. 'Subject: Weekly update with a picture'.
  'Date: Tue, 28 Jul 2026 09:00:00 +0000'. 'MIME-Version: 1.0'.
  'Content-Type: text/html; charset=utf-8'. ''.
  '<html><body><h1>Weekly Update</h1><p>Hi <b>Gareth</b>, here is this week''''s <i>logo</i> and a <a href="https://pharo.org">link</a>:</p><p><img src="https://files.pharo.org/media/logo/logo.png" alt="Pharo"></p><h3>Highlights</h3><ul><li>First story</li><li>Second story</li></ul><blockquote>Quote of the week.</blockquote></body></html>' }.
inbox addItem: (MailItem fromRawSource: raw).
client := app newPresenter: MailClientPresenter.
Smalltalk at: #DemoClient put: client.
client open.
client treeSelectionChanged: inbox.
client messageSelectionChanged: inbox items first.
'opened' ] on: Error do: [ :e | e class name , ' -> ' , (e messageText ifNil: [ '(nil)' ]) ]"""
print("open:", g.ev(code).get("result"))
time.sleep(3.0)
g.ev("PNGReadWriter putForm: Smalltalk currentWorld imageForm onFileNamed: 'C:/Users/Admin/Documents/Claude/PharOffice/tools/shot_mail_morph.png'. 'ok'")
