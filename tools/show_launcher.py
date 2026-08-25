from genie import G
g = G()
# reparent MailApplication onto the shared PharOffice base (keeps its 'store' slot)
g.klass("MailApplication", "PharOfficeApplication", "PharOffice-Mail-UI", ["store"])
g.method("MailApplication class", "appName\n\t^ 'Mail'")
# fresh registry so Mail is discovered
print("reset+apps:", g.ev("PharOffice reset. (PharOffice apps collect: [:a | a name]) asArray"))
code = r"""[ PharOfficeLauncher open. 'opened' ] on: Error do: [:e | e class name, ' -> ', e messageText]"""
print("open:", g.ev(code))
import time; time.sleep(1.2)
print(g.ev("PNGReadWriter putForm: Smalltalk currentWorld imageForm onFileNamed: 'C:/Users/Admin/Documents/Claude/PharOffice/tools/shot_launcher.png'. 'ok'"))
