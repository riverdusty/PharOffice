from genie import G
import shutil, os
g = G()
SRC = "C:/Users/Admin/Documents/Claude/PharOffice/src"

# retire the Mail-only baseline in favour of the suite baseline
print("remove old baseline class:",
      g.ev("(Smalltalk includesKey: #BaselineOfPharOfficeMail) ifTrue: [ (Smalltalk at: #BaselineOfPharOfficeMail) removeFromSystem. #removed ] ifFalse: [ #absent ]"))
old = os.path.join(SRC.replace("/", os.sep), "BaselineOfPharOfficeMail")
if os.path.isdir(old):
    shutil.rmtree(old)
    print("deleted old baseline dir")

pkgs = ["PharOffice-Core", "PharOffice-Storage", "PharOffice-Web",
        "PharOffice-Mail-Model", "PharOffice-Mail-UI",
        "PharOffice-Writer-Model", "PharOffice-Writer-UI",
        "PharOffice-Writer-Tests",
        "PharOffice-Mail-Tests", "PharOffice-Core-Tests",
        "PharOffice-Storage-Tests", "PharOffice-Web-Tests",
        "BaselineOfPharOffice"]
code = """| dir |
dir := '%s' asFileReference.
dir ensureCreateDirectory.
#(%s) do: [ :pkgName |
	(TonelWriter on: dir) writeSnapshot: (MCPackage named: pkgName) snapshot ].
(dir / '.properties') writeStreamDo: [ :s | s nextPutAll: '{ #format : #tonel }' ].
(dir children collect: [ :c | c basename ]) asSortedCollection asArray""" % (
    SRC, " ".join("'%s'" % p for p in pkgs))
print("exported:", g.ev(code))
print("save:", g.save())
