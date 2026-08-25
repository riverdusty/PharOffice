from genie import G
g = G()
code = r"""[ (Smalltalk globals at: #DemoMorph ifAbsent: [nil]) ifNotNil: [:p | [p window close] on: Error do: [:e|]].
| html morph p mp |
html := '<html><body><h1>Weekly Update</h1><p>Hi <b>Gareth</b>, here is our <i>logo</i> and a <a href="https://pharo.org">link</a>:</p><p><img src="https://files.pharo.org/media/logo/logo.png" alt="Pharo"></p><h3>Highlights</h3><ul><li>First story</li><li>Second story</li></ul></body></html>'.
morph := PharoHtmlMorphRenderer render: html width: 700 onLink: [ :u | Transcript showln: u ].
p := SpPresenter new.
mp := p newMorph.
mp morph: morph.
p layout: (SpBoxLayout newTopToBottom add: mp; yourself).
p open.
Smalltalk at: #DemoMorph put: p.
'opened' ] on: Error do: [ :e | e class name , ' -> ' , (e messageText ifNil: [ '(nil)' ]) ]"""
print("open:", g.ev(code).get("result"))
import time; time.sleep(3.0)
g.ev("PNGReadWriter putForm: Smalltalk currentWorld imageForm onFileNamed: 'C:/Users/Admin/Documents/Claude/PharOffice/tools/shot_morphrender.png'. 'ok'")
