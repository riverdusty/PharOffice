from genie import G
g = G()

def run(label, code):
    r = g.ev("[ " + code + " ] on: Error do: [ :e | 'ERR: ' , e class name , ' -> ' , (e messageText ifNil: [ '(nil)' ]) ]")
    print(label, "->", r.get("result") if r.get("success") else r.get("error"))

# 1) does a committed OrderedCollection survive past the transaction?
run("inMemory basic", """| soil tx back |
soil := Soil inMemory.
soil initializeFilesystem.
tx := soil newTransaction.
tx root: (OrderedCollection with: 'hello' with: 42).
tx commit.
tx := soil newTransaction.
back := tx root.
tx abort.
{ back class name. back size. (back at: 1). (back at: 2) }""")

# 2) file-backed round trip through close/reopen (real persistence)
run("file reopen", """| path soil tx |
path := (FileLocator temp / 'pharoffice-soil-spike') asFileReference.
path exists ifTrue: [ path deleteAll ].
soil := Soil new path: path fullName; yourself.
soil initializeFilesystem.
tx := soil newTransaction.
tx root: (OrderedCollection with: 'persisted-value').
tx commit.
soil close.
soil := Soil new path: path fullName; yourself.
soil open.
tx := soil newTransaction.
{ (tx root) first. soil isInitialized }""")

# 3) isInitialized before open on a fresh vs existing path
run("isInitialized fresh", """| path soil |
path := (FileLocator temp / 'pharoffice-soil-fresh') asFileReference.
path exists ifTrue: [ path deleteAll ].
soil := Soil new path: path fullName; yourself.
soil isInitialized""")
