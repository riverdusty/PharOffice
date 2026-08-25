from genie import G
g = G()
# Build the world menu from pragmas and list its top-level item labels.
code = r"""[ | builder menu labels |
builder := PragmaMenuBuilder pragmaKeyword: 'worldMenu' model: RealEstateAgent.
menu := builder menu.
labels := menu items collect: [ :i | i contents asString ].
labels asArray ] on: Error do: [ :e | e class name, ' -> ', e messageText ]"""
print("world menu items:", g.ev(code))
