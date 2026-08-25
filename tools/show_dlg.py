from genie import G
g = G()
code = r"""[| app dlg acc |
app := MailApplication new.
acc := MailAccount new.
acc name: 'Fastmail'; email: 'me@fastmail.com'; incomingProtocol: #imap;
    incomingHost: 'imap.fastmail.com'; incomingPort: 993; incomingSecurity: #ssl;
    incomingUser: 'me@fastmail.com'; incomingPassword: 'secret';
    outgoingHost: 'smtp.fastmail.com'; outgoingPort: 465; outgoingSecurity: #ssl;
    outgoingUser: 'me@fastmail.com'; outgoingPassword: 'secret'.
dlg := app newPresenter: MailAccountDialog.
dlg account: acc.
Smalltalk at: #DemoDlg put: dlg.
[ dlg openModalIsOk ] fork.
'opened'] on: Error do: [:e| e class name, ' -> ', e messageText]"""
print("open:", g.ev(code))
import time; time.sleep(1.3)
print(g.ev("PNGReadWriter putForm: Smalltalk currentWorld imageForm onFileNamed: 'C:/Users/Admin/Documents/Claude/PharOffice/tools/shot_dlg.png'. 'ok'"))
