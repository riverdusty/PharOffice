from genie import G
g = G()
code = r"""[| app acc compose |
MailStore reset.
app := MailApplication new.
acc := MailAccount new.
acc name: 'Fastmail'; email: 'me@fastmail.com'; outgoingHost: 'smtp.fastmail.com'; outgoingPort: 465; outgoingSecurity: #ssl.
app store accounts add: acc.
compose := app newPresenter: MailComposePresenter.
compose fromAccount: acc.
compose open.
Smalltalk at: #DemoCompose put: compose.
'opened'] on: Error do: [:e| e class name, ' -> ', e messageText]"""
print("open:", g.ev(code))
import time; time.sleep(1.2)
print(g.ev("PNGReadWriter putForm: Smalltalk currentWorld imageForm onFileNamed: 'C:/Users/Admin/Documents/Claude/PharOffice/tools/shot_compose.png'. 'ok'"))
