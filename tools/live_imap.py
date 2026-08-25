from genie import G
g = G()
code = r"""[ | c addr caps |
c := ZdcSecureIMAPClient new.
c sniHost: 'mail.inspired.org'.
addr := NetNameResolver addressForName: 'mail.inspired.org' timeout: 20.
c openOnHost: addr port: 993.
caps := c capability.
c logout.
'CAPABILITIES: ' , (' ' join: caps) ] on: Error do: [ :e | 'ERR: ' , e class name , ' -> ' , (e messageText ifNil: [ '(nil)' ]) ]"""
print(g.ev(code, ))
