#!/usr/bin/env python3
"""Raise the ZnLineReader 4 KB line limit that trips on long mail lines
(base64 attachment lines, long DKIM/References headers, long URLs)."""
from genie import G

g = G()

# 64 MB — comfortably covers a big attachment sent as one unwrapped base64 line,
# while still bounding a hostile server.
LIMIT = "67108864"

g.method("PharoMailSecurePop3Client", f"""stream: aStream
	super stream: aStream.
	lineReader ifNotNil: [ lineReader limit: {LIMIT} ]""")

g.method("PharoMailSecureSmtpClient", f"""stream: aStream
	super stream: aStream.
	lineReader ifNotNil: [ lineReader limit: {LIMIT} ]""")

g.report()
