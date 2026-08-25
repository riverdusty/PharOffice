from genie import G
g = G()

def run(label, code):
    r = g.ev("[ " + code + " ] on: Error do: [ :e | 'ERR: ' , e class name , ' -> ' , (e messageText ifNil: [ '(nil)' ]) ]")
    print(label, "->", r.get("result") if r.get("success") else r.get("error"))

# fresh test db under a temp-ish name so we don't touch real data
run("at:put: round-trip across reopen", """| dir db |
dir := (Smalltalk imageDirectory / 'pharoffice-data' / 'spec-test') asFileReference.
dir exists ifTrue: [ dir deleteAll ].
db := (PharOfficeDatabase name: 'spec-test' directory: dir) open.
db at: #settings put: (OrderedDictionary new at: #theme put: 'dark'; at: #fontSize put: 12; yourself).
db close.
"reopen fresh instance from disk"
db := (PharOfficeDatabase name: 'spec-test' directory: dir) open.
{ (db at: #settings) class name. ((db at: #settings) at: #theme). ((db at: #settings) at: #fontSize) }""")

run("incremental add to a collection", """| dir db |
dir := (Smalltalk imageDirectory / 'pharoffice-data' / 'spec-test2') asFileReference.
dir exists ifTrue: [ dir deleteAll ].
db := (PharOfficeDatabase name: 'spec-test2' directory: dir) open.
db commitDo: [ :root | root at: #items put: (OrderedCollection with: 'a') ].
db commitDo: [ :root | (root at: #items) add: 'b' ].
db close.
db := (PharOfficeDatabase name: 'spec-test2' directory: dir) open.
(db at: #items) asArray""")

run("asset write/read on filesystem", """| dir db name bytes |
dir := (Smalltalk imageDirectory / 'pharoffice-data' / 'spec-test3') asFileReference.
dir exists ifTrue: [ dir deleteAll ].
db := (PharOfficeDatabase name: 'spec-test3' directory: dir) open.
bytes := #[80 104 97 114 79 102 102 105 99 101].
name := db writeAsset: 'blob.bin' bytes: bytes.
{ (db assetExists: 'blob.bin'). (db readAssetBytes: 'blob.bin'). (db assetReference: 'blob.bin') fullName }""")

run("registry: named databases distinct", """| a b |
a := PharOfficeStorage databaseNamed: #core.
b := PharOfficeStorage databaseNamed: #mail.
{ a name. b name. (a == (PharOfficeStorage databaseNamed: #core)). (a == b) }""")
