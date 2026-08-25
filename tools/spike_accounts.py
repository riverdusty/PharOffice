from genie import G
g = G()

def run(label, code):
    r = g.ev("[ " + code + " ] on: Error do: [ :e | 'ERR: ' , e class name , ' -> ' , (e messageText ifNil: [ '(nil)' ]) ]")
    print(label, "->", r.get("result") if r.get("success") else r.get("error"))

# Start clean: wipe core DB and in-memory caches
run("wipe core db", """| dir |
PharOfficeStorage reset.
MailStore reset.
dir := (Smalltalk imageDirectory / 'pharoffice-data' / 'core') asFileReference.
dir exists ifTrue: [ dir deleteAll ].
'clean'""")

# Save an account via MailStore, then simulate a restart (reset caches so
# everything is re-read from disk) and verify it round-trips.
run("account persists across simulated restart", """| store acc |
store := MailStore default.
acc := MailAccount new
	name: 'Inspired'; email: 'g@inspired.org'; realName: 'Gareth';
	incomingProtocol: #imap; incomingHost: 'mail.inspired.org'; incomingPort: 993;
	incomingSecurity: #ssl; incomingUser: 'g@inspired.org'; incomingPassword: 'topsecret';
	outgoingHost: 'mail.inspired.org'; outgoingPort: 465; outgoingSecurity: #ssl;
	outgoingUser: 'g@inspired.org'; outgoingPassword: 'topsecret'; yourself.
store addAccount: acc.
"simulate restart: drop caches, close DB, reopen from disk"
MailStore reset.
PharOfficeStorage reset.
store := MailStore default.
{ store accounts size.
  store accounts first name.
  store accounts first incomingHost.
  store accounts first incomingPort.
  store accounts first incomingSecurity.
  store accounts first incomingPassword.
  store accounts first outgoingSecurity }""")

# transient ivars: announcer + folders come back nil then lazily rebuild
run("transient state rebuilds", """| acc |
acc := MailStore default accounts first.
{ acc announcer class name. acc folders class name. acc inbox name }""")
