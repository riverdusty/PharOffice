from genie import G
g = G()
code = r"""[ (Smalltalk at: #DemoWeb ifAbsent: [nil]) ifNotNil: [:p | [p window close] on: Error do: [:e|]].
| html p |
html := '<html><body><h1>PharOffice Web</h1><p>Hello <b>Gareth</b>, this is a <i>rich</i> HTML email rendered by our own <a href="https://pharo.org">web renderer</a>. It supports <u>underline</u> and <code>inline code</code>.</p><h3>What works</h3><ul><li>Headings and paragraphs</li><li><b>Bold</b>, <i>italic</i>, <u>underline</u></li><li>Clickable <a href="https://example.org">links</a></li></ul><blockquote>Quoted text appears in a muted colour.</blockquote><hr><p>Regards,<br>The PharOffice Team</p></body></html>'.
p := PharoWebPresenter new.
p open.
p renderHtml: html.
Smalltalk at: #DemoWeb put: p.
'opened' ] on: Error do: [ :e | e class name , ' -> ' , (e messageText ifNil: [ '(nil)' ]) ]"""
print("open:", g.ev(code).get("result"))
import time; time.sleep(1.3)
g.ev("PNGReadWriter putForm: Smalltalk currentWorld imageForm onFileNamed: 'C:/Users/Admin/Documents/Claude/PharOffice/tools/shot_web.png'. 'ok'")
