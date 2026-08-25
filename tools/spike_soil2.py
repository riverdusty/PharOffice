from genie import G
g = G()

def run(label, code):
    r = g.ev("[ " + code + " ] on: Error do: [ :e | 'ERR: ' , e class name , ' -> ' , (e messageText ifNil: [ '(nil)' ]) ]")
    print(label, "->", r.get("result") if r.get("success") else r.get("error"))

# real persistence: write, close, reopen from disk, read back
run("file round-trip", """| path soil tx val |
path := (FileLocator temp / 'pharoffice-soil-check') asFileReference.
path exists ifTrue: [ path deleteAll ].
soil := Soil new path: path fullName; yourself.
soil initializeFilesystem.
tx := soil newTransaction.
tx root: (OrderedDictionary new at: #greeting put: 'persisted-ok'; at: #n put: 3; yourself).
tx commit.
soil close.
soil := Soil new path: path fullName; yourself.
soil open.
tx := soil newTransaction.
val := { (tx root at: #greeting). (tx root at: #n) }.
tx abort.
soil close.
val""")
