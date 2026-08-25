from genie import G
g = G()
def run(label, code):
    r = g.ev("[ " + code + " ] on: Error do: [ :e | 'ERR: ' , e class name , ' -> ' , (e messageText ifNil: [ '(nil)' ]) ]")
    print(label, "->", r.get("result") if r.get("success") else r.get("error"))

# 1x1 transparent PNG as a data: URI -> Form (no network)
run("data-uri PNG -> Form", """| b64 bytes form |
b64 := 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+M8AAAMBAQDJ/pLvAAAAAElFTkSuQmCC'.
bytes := b64 base64Decoded.
form := ImageReadWriter formFromStream: bytes readStream.
{ form class name. form width. form height }""")

# network fetch over https
run("https fetch -> Form", """| bytes form |
bytes := ZnClient new
	beOneShot;
	url: 'https://files.pharo.org/media/logo/logo.png';
	get.
form := ImageReadWriter formFromStream: bytes readStream.
{ form class name. form width. form height }""")

# network fetch over http
run("http fetch -> Form", """| bytes form |
bytes := ZnClient new beOneShot; url: 'http://placehold.co/40x20.png'; get.
form := ImageReadWriter formFromStream: bytes readStream.
{ form width. form height }""")
