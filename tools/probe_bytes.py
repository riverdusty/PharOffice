from genie import G
g = G()
code = r"""[ | c addr cls |
c := ZdcSecureIMAPClient new.
c sniHost: 'mail.inspired.org'.
addr := NetNameResolver addressForName: 'mail.inspired.org' timeout: 20.
c openOnHost: addr port: 993.
c ensureConnection.
cls := (c stream next: 3) class name.
c logout.
'stream next: returns a ' , cls ] on: Error do: [ :e | 'ERR: ' , e class name , ' -> ' , (e messageText ifNil: [ '(nil)' ]) ]"""
print(g.ev(code).get("result"))
